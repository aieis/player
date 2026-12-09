import os
import subprocess
import random

SCRIPT_DIR = os.path.dirname(__file__)
VIDEO_REL_PATH = "../resources/vid_noaudio.mp4"
VIDEO_OUTPUT_REL_PATH = "../resources/vid_shuffled.mp4"
OUTPUT_FILE_REL_PATH = "../resources/transition.txt"

VIDEO_PATH = os.path.join(SCRIPT_DIR, VIDEO_REL_PATH)
VIDEO_OUTPUT_PATH = os.path.join(SCRIPT_DIR, VIDEO_OUTPUT_REL_PATH)
OUTPUT_FILE_PATH = os.path.join(SCRIPT_DIR, OUTPUT_FILE_REL_PATH)

MIN_SLICE = 3 # in seconds

def get_video_duration():
    cmd = [
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        VIDEO_PATH,
    ]

    print(" ".join(cmd))

    out = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return float(out.stdout.strip())


def get_video_framerate():
    cmd = [
        "ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
        "stream=avg_frame_rate", "-of", "default=noprint_wrappers=1:nokey=1",
        VIDEO_PATH
    ]

    print(" ".join(cmd))

    out = subprocess.run(cmd, capture_output=True, text=True, check=True)
    out = out.stdout.strip()

    num, dem = out.split("/")
    num, dem = float(num), float(dem)

    return num / dem

def rebuild_vid(sequence: list[int], sections: list[tuple[float, float]]):
    filters = []
    inputs = ""
    for i, clip_pos in enumerate(sequence):
        (s, e) = sections[clip_pos]

        filters.append(f"[0:v]trim=start={s}:end={e},setpts=PTS-STARTPTS[v{i}]")
        inputs += f"[v{i}]"

    filters.append(f"{inputs}concat=n={len(sequence)}:v=1[v]")

    cmd = ["ffmpeg", "-y", "-v", "error", "-i", VIDEO_PATH, "-filter_complex", ";".join(filters), "-map", "[v]"]

    cmd.append(VIDEO_OUTPUT_PATH)

    print(" ".join(cmd))

    subprocess.run(cmd, check=True)


def splice_vid():
    if os.path.exists(OUTPUT_FILE_PATH):
        print("Files already exist. Remove to continue")
        return

    duration = get_video_duration()
    framerate = get_video_framerate()

    sections = [(i*MIN_SLICE, min((i+1) * MIN_SLICE, duration)) for i in range(int(duration/MIN_SLICE))]

    sections.append((sections[-1][1], duration))
    print("Sections: ", sections)

    sequence = list(range(len(sections) - 1))
    random.shuffle(sequence)

    sequence.append(len(sections) - 1)

    print("Sequence: ", sequence)

    new_section_frames = []
    new_section_jumps = []

    current_runtime = 0.0
    for i, clip_pos in enumerate(sequence):
        (s, e) = sections[clip_pos]

        start_frame = int(current_runtime * framerate)
        current_runtime += (e - s)
        end_frame = int(current_runtime * framerate) - 1

        new_section_frames.append((start_frame, end_frame))

        target_clip_id = sequence.index((clip_pos + 1) % len(sections))

        new_section_jumps.append((i, target_clip_id))

    output_file_lines = []
    output_file_lines.append("[general]")
    output_file_lines.append("start=s0.0")
    output_file_lines.append("")


    output_file_lines.append("[sequence0]")
    for i, (start, end) in enumerate(new_section_frames):
        output_file_lines.append(f"s0.{i} {start} {end}")

    output_file_lines.append("")

    output_file_lines.append("[jumps]")
    for src, dst in new_section_jumps:
        output_file_lines.append(f"s0.{src} s0.{dst}")


    with open(OUTPUT_FILE_PATH, "w") as fd:
        for ln in output_file_lines:
            fd.write(f"{ln}\n")

    rebuild_vid(sequence, sections)


def main():
    splice_vid()


if __name__ == "__main__":
    main()
