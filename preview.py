"""Serve dist on loopback, including the byte ranges used for MP4 playback."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import re
import sys


class Preview(SimpleHTTPRequestHandler):
    def send_head(self):
        path = Path(self.translate_path(self.path))
        request = self.headers.get("Range", "")
        self.bytes_left = None
        if path.suffix != ".mp4" or not path.is_file():
            return super().send_head()

        size = path.stat().st_size
        match = re.fullmatch(r"bytes=(\d*)-(\d*)", request)
        first, last = 0, size - 1
        if match:
            start, end = match.groups()
            if start:
                first = int(start)
                if end:
                    last = min(last, int(end))
            elif end:
                first = max(0, size - int(end))
            if first > last:
                self.send_response(416)
                self.send_header("Content-Range", f"bytes */{size}")
                self.end_headers()
                return None

        handle = path.open("rb")
        handle.seek(first)
        self.bytes_left = last - first + 1
        self.send_response(206 if match else 200)
        self.send_header("Content-Type", "video/mp4")
        self.send_header("Accept-Ranges", "bytes")
        if match:
            self.send_header("Content-Range", f"bytes {first}-{last}/{size}")
        self.send_header("Content-Length", str(self.bytes_left))
        self.end_headers()
        return handle

    def copyfile(self, source, outputfile):
        try:
            if self.bytes_left is None:
                return super().copyfile(source, outputfile)
            while self.bytes_left:
                chunk = source.read(min(self.bytes_left, 65536))
                if not chunk:
                    break
                outputfile.write(chunk)
                self.bytes_left -= len(chunk)
        except (BrokenPipeError, ConnectionResetError):
            pass


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 4317
    handler = partial(Preview, directory=str(Path(__file__).resolve().parent / "dist"))
    with ThreadingHTTPServer(("127.0.0.1", port), handler) as server:
        print(f"Preview at http://127.0.0.1:{port}/", flush=True)
        server.serve_forever()
