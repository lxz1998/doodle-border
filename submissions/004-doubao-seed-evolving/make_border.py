from PIL import Image, ImageDraw
import random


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

    base_x1 = 13 * SCALE
    base_y1 = 8 * SCALE
    base_x2 = CANVAS_W - base_x1
    base_y2 = CANVAS_H - base_y1
    corner_r = 5 * SCALE

    points = []
    start_top = (base_x1 + corner_r, base_y1)

    # 上边鼓包
    top_widths = [46, 56, 38, 52, 42, 54, 36, 50, 40, 56, 38, 48, 36]
    top_heights = [6, 8, 4, 8, 6, 8, 4, 6, 8, 8, 4, 6, 6]
    cx, cy = start_top
    for w, h in zip(top_widths, top_heights):
        p0 = (cx, cy)
        p2 = (cx + w, cy)
        p1 = (cx + w / 2, cy - h)
        seg = quadratic_bezier(p0, p1, p2)
        points.extend(seg[:-1])
        cx += w
    end_top = (cx, cy)

    # 右上角转角
    p0 = end_top
    p2 = (base_x2, base_y1 + corner_r)
    p1 = (base_x2 + 3 * SCALE, base_y1 - 3 * SCALE)
    seg = quadratic_bezier(p0, p1, p2, n=12)
    points.extend(seg[:-1])

    # 右边鼓包
    right_heights = [44, 32, 46, 30]
    right_widths = [6, 8, 4, 8]
    cx, cy = p2
    for h, w in zip(right_heights, right_widths):
        p0 = (cx, cy)
        p2 = (cx, cy + h)
        p1 = (cx + w, cy + h / 2)
        seg = quadratic_bezier(p0, p1, p2)
        points.extend(seg[:-1])
        cy += h
    end_right = (cx, cy)

    # 右下角转角
    p0 = end_right
    p2 = (base_x2 - corner_r, base_y2)
    p1 = (base_x2 + 3 * SCALE, base_y2 + 3 * SCALE)
    seg = quadratic_bezier(p0, p1, p2, n=12)
    points.extend(seg[:-1])

    # 下边鼓包
    bottom_widths = [36, 48, 38, 56, 40, 50, 36, 54, 42, 52, 38, 56, 46]
    bottom_heights = [6, 4, 8, 6, 8, 4, 8, 6, 8, 4, 8, 6, 6]
    cx, cy = p2
    for w, h in zip(bottom_widths, bottom_heights):
        p0 = (cx, cy)
        p2 = (cx - w, cy)
        p1 = (cx - w / 2, cy + h)
        seg = quadratic_bezier(p0, p1, p2)
        points.extend(seg[:-1])
        cx -= w
    end_bottom = (cx, cy)

    # 左下角转角
    p0 = end_bottom
    p2 = (base_x1, base_y2 - corner_r)
    p1 = (base_x1 - 4 * SCALE, base_y2 + 3 * SCALE)
    seg = quadratic_bezier(p0, p1, p2, n=12)
    points.extend(seg[:-1])

    # 左边鼓包
    left_heights = [30, 46, 32, 44]
    left_widths = [6, 8, 4, 8]
    cx, cy = p2
    for h, w in zip(left_heights, left_widths):
        p0 = (cx, cy)
        p2 = (cx, cy - h)
        p1 = (cx - w, cy - h / 2)
        seg = quadratic_bezier(p0, p1, p2)
        points.extend(seg[:-1])
        cy -= h
    end_left = (cx, cy)

    # 左上角转角闭合
    p0 = end_left
    p2 = start_top
    p1 = (base_x1 - 4 * SCALE, base_y1 - 3 * SCALE)
    seg = quadratic_bezier(p0, p1, p2, n=12)
    points.extend(seg)

    # 绘制手绘效果
    img = Image.new('RGBA', (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    n_points = len(points)
    i = 0

    while i < n_points - 1:
        # 随机断笔 1-3px（输出尺寸）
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

    # 超采样缩放抗锯齿
    img = img.resize((OUTPUT_W, OUTPUT_H), Image.LANCZOS)
    img.save('border.png', 'PNG')
