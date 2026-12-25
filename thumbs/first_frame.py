"""The cover as the very first frame of a reel (1/30 s; length, sound and every other frame stay the same).

Instagram takes the first frame as the cover when nobody chooses one, so the reel shows its topic in the grid even if the
person (or agent) who posts it sets no cover.

Both engines put the cover in during their last encode (PUT below). For a finished file:
  python3 first_frame.py VIDEO.mp4 COVER.jpg [OUT.mp4]      without OUT the video itself is replaced; one more encode, about 80 s"""
import os, shutil, subprocess, sys, tempfile
# input 0 = the video, input 1 = the cover (1080x1920 JPEG); the output pad is [v]
PUT = "[1:v]scale=1080:1920:out_range=tv,format=yuv420p[c];[0:v]format=yuv420p[a];[a][c]overlay=enable='eq(n,0)'[v]"
LIMIT = 20 * 1024 * 1024 - 300000     # the site copies files up to 20 MB as they are


def times(f):
    o = subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'packet=pts_time', '-of', 'csv=p=0', f], text=True)
    return sorted(float(x.strip(',')) for x in o.split())


def check(src, dst):
    """Same number of frames, even spacing, no decoding errors."""
    a, b = times(src), times(dst); e = subprocess.run(['ffmpeg', '-v', 'error', '-i', dst, '-f', 'null', '-'], capture_output=True, text=True).stderr
    return len(a) == len(b) and {round((y - x) * 30, 2) for x, y in zip(b, b[1:])} == {1.0} and abs(b[0] - a[0]) < .002 and not e.strip()


def first_frame(src, jpg, dst=None):
    size, T = os.path.getsize(src), times(src); kbps = int(min(9000, LIMIT * 8 / (T[-1] + 1 / 30) / 1000 - 180))
    with tempfile.TemporaryDirectory() as t:
        out = os.path.join(t, 'out.mp4'); a = ['ffmpeg', '-v', 'error', '-y', '-i', src, '-i', jpg, '-filter_complex', PUT, '-map', '[v]']
        v = ['-c:v', 'libx264', '-preset', 'faster', '-b:v', f'{kbps}k', '-maxrate', '6500k', '-bufsize', '12000k', '-g', '60', '-pix_fmt', 'yuv420p', '-passlogfile', os.path.join(t, 'log')]
        subprocess.run(a + ['-an'] + v + ['-pass', '1', '-f', 'mp4', '/dev/null'], check=True)
        subprocess.run(a + ['-map', '0:a'] + v + ['-pass', '2', '-c:a', 'copy', '-movflags', '+faststart', out], check=True)
        if not check(src, out): raise SystemExit('first_frame: the new file is not clean; the video was left as it was')
        dst = dst or src; tmp = dst + '.tmp'; shutil.copyfile(out, tmp); os.replace(tmp, dst)
    print(f'cover is the first frame of {os.path.basename(dst)}: {size / 1e6:.1f} -> {os.path.getsize(dst) / 1e6:.1f} MB'); return dst


if __name__ == '__main__': first_frame(*sys.argv[1:4])
