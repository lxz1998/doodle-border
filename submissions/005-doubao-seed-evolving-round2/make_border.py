from PIL import Image, ImageDraw
import random

random.seed(42)


def quadratic_bezier(p0, p1, p2, n=15):
    points = []
    for i in range(n):
        t = i / (n - 1)
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]
        points.append((x, y))
    return points


if __name__ == "__main__":
    SCALE = 2
    CANVAS_W = 332 * SCALE
    CANVAS_H = 102 * SCALE
    OUTPUT_W = 332
    OUTPUT_H = 102
    BROWN = (92, 56, 32, 255)

    # 1x设计参数转2x画布像素
    BASE_MARGIN_1X = 18
    CORNER_R_1X = 2
    base_x1 = BASE_MARGIN_1X * SCALE
    base_y1 = BASE_MARGIN_1X * SCALE
    base_x2 = CANVAS_W - base_x1
    base_y2 = CANVAS_H - base_y1
    corner_r = CORNER_R_1X * SCALE

    points = []
    start_top = (base_x1 + corner_r, base_y1)

    # 上边：3个鼓包，宽度差≥30%，平均尺寸符合90~100px量级
    top_widths_1x = [82, 100, 110]
    top_widths = [w * SCALE for w in top_widths_1x]
    cx, cy = start_top
    for w in top_widths:
        h = random.randint(10, 14) * SCALE
        p0 = (cx, cy)
        p2 = (cx + w, cy)
        p1 = (cx + w / 2, cy - h)
        seg = quadratic_bezier(p0, p1, p2)
        points.extend(seg[:-1])
        cx += w
    end_top = (cx, cy)

    # 右上角转角
    h_corner = random.randint(10, 14) * SCALE
    p0 = end_top
    p2 = (base_x2, base_y1 + corner_r)
    p1 = (base_x2 + h_corner, base_y1 - h_corner)
    seg = quadratic_bezier(p0, p1, p2, n=12)
    points.extend(seg[:-1])

    # 右边：1个短边鼓包，宽度符合60~70px要求
    short_width_1x = 62
    short_width = short_width_1x * SCALE
    h_right = random.randint(10, 14) * SCALE
    cx, cy = p2
    p0 = (cx, cy)
    p2 = (cx, cy + short_width)
    p1 = (cx + h_right, cy + short_width / 2)
    seg = quadratic_bezier(p0, p1, p2)
    points.extend(seg[:-1])
    end_right = (cx, cy)

    # 右下角转角
    h_corner = random.randint(10, 14) * SCALE
    p0 = end_right
    p2 = (base_x2 - corner_r, base_y2)
    p1 = (base_x2 + h_corner, base_y2 + h_corner)
    seg = quadratic_bezier(p0, p1, p2, n=12)
    points.extend(seg[:-1])

    # 下边：3个鼓包
    bottom_widths = top_widths
    cx, cy = p2
    for w in bottom_widths:
        h = random.randint(10, 14) * SCALE
        p0 = (cx, cy)
        p2 = (cx - w, cy)
        p1 = (cx - w / 2, cy + h)
        seg = quadratic_bezier(p0, p1, p2)
        points.extend(seg[:-1])
        cx -= w
    end_bottom = (cx, cy)

    # 左下角转角
    h_corner = random.randint(10, 14) * SCALE
    p0 = end_bottom
    p2 = (base_x1, base_y2 - corner_r)
    p1 = (base_x1 - h_corner, base_y2 + h_corner)
    seg = quadratic_bezier(p0, p1, p2, n=12)
    points.extend(seg[:-1])

    # 左边：1个短边鼓包
    h_left = random.randint(10, 14) * SCALE
    cx, cy = p2
    p0 = (cx, cy)
    p2 = (cx, cy - short_width)
    p1 = (cx - h_left, cy - short_width / 2)
    seg = quadratic_bezier(p0, p1, p2)
    points.extend(seg[:-1])
    end_left = (cx, cy)

    # 左上角转角闭合
    h_corner = random.randint(10, 14) * SCALE
    p0 = end_left
    p2 = start_top
    p1 = (base_x1 - h_corner, base_y1 - h_corner)
    seg = quadratic_bezier(p0, p1, p2, n=12)
    points.extend(seg)

    # 手绘效果绘制逻辑完全保留
    img = Image.new('RGBA', (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    n_points = len(points)
    i = 0

    while i < n_points - 1:
        # 随机断笔
        if random.random() < 0.06:
            gap = random.randint(1, 3)
            i += gap
            continue

        # 随机线宽模拟马克笔
        r = random.random()
        if r < 0.15:
            line_w = 2
        elif r < 0.85:
            line_w = 4
        else:
            line_w = 6

        seg_len = random.randint(5, 12)
        end_i = min(i + seg_len, n_points - 1)
        draw.line(points[i:end_i + 1], fill=BROWN, width=line_w, joint='curve')
        i = end_i

    # 2x超采样缩放抗锯齿
    img = img.resize((OUTPUT_W, OUTPUT_H), Image.LANCZOS)
    img.save('border.png', 'PNG')
