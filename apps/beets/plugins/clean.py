"""Strip FLAC/MP3/Opus files down to a fixed set of blocks and tags."""

import concurrent.futures
import contextvars
import os
import subprocess

from mutagen import MutagenError
from mutagen.flac import FLAC
from mutagen.id3 import ID3
from mutagen.oggopus import OggOpus

from beets import ui
from beets.plugins import BeetsPlugin
from beets.util import syspath


class CleanPlugin(BeetsPlugin):
    def __init__(self):
        super().__init__()

        self.config.add(
            {
                "auto": True,
                "threads": os.cpu_count() or 1,
                "metaflac_command_path": "metaflac",
                "arguments": [
                    "--remove",
                    "--dont-use-padding",
                    "--block-type=APPLICATION",
                    "--block-type=CUESHEET",
                    "--block-type=PADDING",
                    "--block-type=PICTURE",
                    "--block-type=SEEKTABLE",
                ],
                "tags_to_keep": [
                    "ALBUM",
                    "ALBUMARTIST",
                    "ARTIST",
                    "COMMENT",
                    "COMPOSER",
                    "DISCNUMBER",
                    "FLAC_ARGUMENTS",
                    "GENRE",
                    "LYRICS",
                    "METAFLAC_ARGUMENTS",
                    "PERFORMER",
                    "REPLAYGAIN_REFERENCE_LOUDNESS",
                    "REPLAYGAIN_ALBUM_GAIN",
                    "REPLAYGAIN_ALBUM_PEAK",
                    "REPLAYGAIN_TRACK_GAIN",
                    "REPLAYGAIN_TRACK_PEAK",
                    "TITLE",
                    "TOTALDISCS",
                    "TOTALTRACKS",
                    "TRACKNUMBER",
                    "YEAR",
                ],
                "opus_tags_to_keep": [
                    "ALBUM",
                    "ALBUMARTIST",
                    "ARTIST",
                    "COMMENT",
                    "COMPOSER",
                    "DISCNUMBER",
                    "GENRE",
                    "LYRICS",
                    "PERFORMER",
                    "REPLAYGAIN_REFERENCE_LOUDNESS",
                    "REPLAYGAIN_ALBUM_GAIN",
                    "REPLAYGAIN_ALBUM_PEAK",
                    "REPLAYGAIN_TRACK_GAIN",
                    "REPLAYGAIN_TRACK_PEAK",
                    "TITLE",
                    "TOTALDISCS",
                    "TOTALTRACKS",
                    "TRACKNUMBER",
                    "YEAR",
                ],
                "mp3_frames_to_keep": [
                    "COMM",
                    "TALB",
                    "TBPM",
                    "TCOM",
                    "TCON",
                    "TDRC",
                    "TIT2",
                    "TKEY",
                    "TPE1",
                    "TPE2",
                    "TPOS",
                    "TRCK",
                    "USLT",
                ],
                "mp3_txxx_to_keep": [
                    "ACOUSTID_FINGERPRINT",
                    "ACOUSTID_ID",
                    "MUSICBRAINZ_ALBUMARTISTID",
                    "MUSICBRAINZ_ALBUMID",
                    "MUSICBRAINZ_ARTISTID",
                    "MUSICBRAINZ_RELEASEGROUPID",
                    "MUSICBRAINZ_RELEASETRACKID",
                    "MUSICBRAINZ_TRACKID",
                    "MUSICBRAINZ_WORKID",
                    "REPLAYGAIN_REFERENCE_LOUDNESS",
                    "REPLAYGAIN_ALBUM_GAIN",
                    "REPLAYGAIN_ALBUM_PEAK",
                    "REPLAYGAIN_TRACK_GAIN",
                    "REPLAYGAIN_TRACK_PEAK",
                ],
            }
        )

        if self.config["auto"].get(bool):
            self.register_listener("item_imported", self.on_item_imported)
            self.register_listener("album_imported", self.on_album_imported)

        # Unlike the FLAC listeners above, this isn't gated behind `auto`:
        # converted MP3/Opus files are usually not library items (e.g. when
        # `convert.keep_new` is off), so there is no `beets clean`-style
        # command that could reach them afterwards. Cleaning has to happen
        # as part of the convert step itself, whether that step is run
        # manually or automatically.
        self.register_listener("after_convert", self.on_after_convert)

    def commands(self):
        cmd = ui.Subcommand(
            "clean",
            help="strip FLAC files to the configured blocks and tags",
        )

        def func(lib, opts, args):
            self._run_parallel(lib.items(ui.decargs(args)), self.process_item)

        cmd.func = func
        return [cmd]

    def on_item_imported(self, lib, item):
        self.process_item(item)

    def on_album_imported(self, lib, album):
        self._run_parallel(album.items(), self.process_item)

    def on_after_convert(self, item, dest, keepnew):
        path = syspath(dest)
        if isinstance(path, bytes):
            path = path.decode()

        extension = os.path.splitext(path)[1].lower()
        if extension == ".mp3":
            self.clean_mp3(path)
        elif extension == ".opus":
            self.clean_opus(path)

    def process_item(self, item):
        if item.format != "FLAC":
            return
        self.clean(item)

    def _run_parallel(self, items, func):
        threads = self.config["threads"].get(int)

        # Item paths are resolved lazily on first access, by expanding the
        # DB-stored value against beets' music directory, which is tracked
        # in a contextvar set on the main thread. That var isn't inherited
        # by worker threads by default, so without copying it explicitly,
        # the first (path-resolving) access from a worker thread silently
        # returns the un-expanded, directory-relative path instead.
        with concurrent.futures.ThreadPoolExecutor(
            max_workers=threads
        ) as executor:
            # Each task needs its own context snapshot -- a single Context
            # object can't be entered by more than one call at a time, so
            # sharing one across tasks would serialize them (or, run
            # concurrently, raise "cannot enter context: already entered").
            futures = [
                executor.submit(contextvars.copy_context().run, func, item)
                for item in items
            ]
            for future in concurrent.futures.as_completed(futures):
                future.result()

    def _run(self, argv):
        return subprocess.run(
            argv,
            capture_output=True,
            text=True,
        )

    def clean(self, item):
        path = syspath(item.path)
        if isinstance(path, bytes):
            path = path.decode()

        metaflac_command = self.config["metaflac_command_path"].get(str)
        arguments = self.config["arguments"].get(list)
        tags_to_keep = self.config["tags_to_keep"].get(list)

        try:
            tags = FLAC(path).tags or {}
        except MutagenError as exc:
            self._log.error("failed to read tags from {}: {}", path, exc)
            return

        # A tag can have several values (e.g. one GENRE per genre), each of
        # which has to be set separately.
        set_tag_arguments = [
            f"--set-tag={tag}={value}"
            for tag in tags_to_keep
            if tag in tags
            for value in tags[tag]
            if value
        ]

        # Remove and set the tags in a single command, so that the file is
        # never left without its tags if something fails.
        result = self._run(
            [metaflac_command, "--remove-all-tags", *set_tag_arguments, path]
        )

        if result.returncode == 0:
            result = self._run([metaflac_command, *arguments, path])

        if result.returncode != 0:
            self._log.error(
                "failed to clean {}: {}", path, result.stderr.strip()
            )
            return

        self._log.info("cleaned {}", path)

    def clean_opus(self, path):
        tags_to_keep = {
            tag.upper()
            for tag in self.config["opus_tags_to_keep"].get(list)
        }

        try:
            tags = OggOpus(path)
        except MutagenError as exc:
            self._log.error("failed to read tags from {}: {}", path, exc)
            return

        # beets writes unset fields as empty tags, so drop those even when
        # they're on the keep list.
        for key in list(tags.keys()):
            if key.upper() not in tags_to_keep or not any(tags[key]):
                del tags[key]

        try:
            tags.save(padding=lambda _: 0)
        except MutagenError as exc:
            self._log.error("failed to clean {}: {}", path, exc)
            return

        self._log.info("cleaned {}", path)

    def clean_mp3(self, path):
        frames_to_keep = set(self.config["mp3_frames_to_keep"].get(list))
        txxx_to_keep = {
            tag.upper() for tag in self.config["mp3_txxx_to_keep"].get(list)
        }

        try:
            tags = ID3(path)
        except MutagenError as exc:
            self._log.error("failed to read tags from {}: {}", path, exc)
            return

        for key in list(tags.keys()):
            frame = tags[key]
            if frame.FrameID == "TXXX":
                keep = frame.desc.upper() in txxx_to_keep
            else:
                keep = frame.FrameID in frames_to_keep
            # beets writes unset fields as empty frames (e.g. an empty USLT),
            # so drop those even when they're on the keep list.
            if not keep or not str(frame):
                del tags[key]

        try:
            tags.save(path, v1=0, v2_version=4, padding=lambda _: 0)
        except MutagenError as exc:
            self._log.error("failed to clean {}: {}", path, exc)
            return

        self._log.info("cleaned {}", path)
