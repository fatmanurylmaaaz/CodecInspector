def format_size(size):
    """
    Byte -> KB / MB / GB
    """

    size = float(size)

    units = ["B", "KB", "MB", "GB"]

    index = 0

    while size >= 1024 and index < len(units)-1:
        size /= 1024
        index += 1

    return f"{size:.2f} {units[index]}"


def format_bitrate(bitrate):
    """
    bit/s -> kbps / Mbps
    """

    bitrate = float(bitrate)

    if bitrate >= 1_000_000:
        return f"{bitrate/1_000_000:.2f} Mbps"

    return f"{bitrate/1000:.2f} kbps"


def format_duration(seconds):
    """
    3672 -> 01:01:12
    """

    seconds = int(seconds)

    h = seconds // 3600
    m = (seconds % 3600) // 60
    s = seconds % 60

    return f"{h:02}:{m:02}:{s:02}"