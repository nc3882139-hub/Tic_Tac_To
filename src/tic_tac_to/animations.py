"""Small, dependency-free Tkinter animation helpers."""


def hex_to_rgb(color):
    color = color.lstrip("#")
    return tuple(int(color[index:index + 2], 16) for index in (0, 2, 4))


def interpolate_color(start_color, target_color, progress):
    start = hex_to_rgb(start_color)
    target = hex_to_rgb(target_color)
    channels = (
        round(current + (destination - current) * progress)
        for current, destination in zip(start, target)
    )
    return "#%02x%02x%02x" % tuple(channels)


def line_endpoint(start, end, progress):
    start_x, start_y = start
    end_x, end_y = end
    return (
        start_x + (end_x - start_x) * progress,
        start_y + (end_y - start_y) * progress,
    )


def oval_bounds(center_x, center_y, radius):
    return (
        center_x - radius,
        center_y - radius,
        center_x + radius,
        center_y + radius,
    )
