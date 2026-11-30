"""Draw the 'Pocket Sky' calculator frame. Run: python make_border.py (Pillow)."""
from pathlib import Path
from math import hypot, sin, ceil
from PIL import Image, ImageDraw

S = 12
mask = Image.new('L', (332*S, 102*S))
pen = ImageDraw.Draw(mask)


def stroke(start, curves, widths=(1.55, 0.34), phase=0, lifts=()):
    """Roll a round nib along cubic curves. Pressure follows arc length, not nodes."""
    x, y = start
    last = start
    travel = 0.0
    samples = []
    for ax, ay, bx, by, ex, ey in curves:
        n = ceil(8 * (hypot(ax-x, ay-y)+hypot(bx-ax, by-ay)+hypot(ex-bx, ey-by)))+1
        for i in range(n+1):
            t = i/n; u = 1-t
            px = u**3*x+3*u*u*t*ax+3*u*t*t*bx+t**3*ex
            py = u**3*y+3*u*u*t*ay+3*u*t*t*by+t**3*ey
            travel += hypot(px-last[0], py-last[1]); last = (px, py)
            width = widths[0]+widths[1]*(sin(travel*.19+phase)+.56*sin(travel*.49+.8)+.27*sin(travel*.91))
            samples.append((travel, px, py, width))
        x, y = ex, ey
    cuts = []
    for location in lifts:
        best = None
        for j in range(5, len(samples)-5):
            d, px, py, _ = samples[j]
            if abs(d-location) > 10:
                continue
            dx = samples[j+5][1] - samples[j-5][1]
            dy = samples[j+5][2] - samples[j-5][2]
            axis = px if abs(dx) >= abs(dy) else py
            score = (min(abs(dx),abs(dy))/(hypot(dx,dy) or 1)
                     + 2.5*abs(axis % 1 - .5) + .012*abs(d-location))
            if best is None or score < best[0]:
                best = score, d
        cuts.append(best[1])
    for d, px, py, width in samples:
        if any(abs(d-c) < (1.91+width)/2 for c in cuts):
            continue
        r = width*S/2
        pen.ellipse((px*S-r, py*S-r, px*S+r, py*S+r), fill=255)

# Clockwise contour. Each puff has its own shoulder and crest; the two
# diagonal ornaments replace a piece of the contour rather than sitting on it.
stroke((15.0,9.2), [
 (17.2,6.0,23.9,5.5,26.0,9.6), (26.7,5.4,34.1,3.7,39.1,6.4), (41.5,7.7,41.5,8.6,42.2,9.3),
 (43.2,6.7,46.0,6.6,47.6,8.8), (48.4,6.2,51.1,6.0,52.8,9.1),
 (56.0,3.7,68.6,4.1,73.6,5.9), (77.1,6.7,79.3,7.6,80.0,9.6),
 (81.0,6.7,85.2,6.5,86.9,9.0), (88.4,5.2,96.4,4.5,100.2,7.1), (103.4,6.8,105.1,7.1,107.0,9.6),
 (112.6,4.7,122.9,4.1,128.5,8.9), (130.6,6.6,135.2,6.5,137.0,9.7),
 (139.7,4.4,151.8,3.9,157.6,7.7), (162.8,5.0,169.8,5.6,172.6,9.5),
 (175.9,7.4,179.2,7.0,182.0,9.2), (185.2,3.9,198.9,4.0,203.2,8.7),
 (208.0,6.3,215.4,6.3,218.0,9.9), (219.8,7.1,222.1,6.3,225.1,7.4),
 (228.3,4.6,238.0,4.2,241.8,9.1), (245.5,5.6,253.1,6.1,255.2,8.9),
 (258.4,3.9,275.8,4.1,279.8,9.8), (282.7,7.3,286.8,6.6,290.2,8.9),
 (293.2,5.1,300.5,4.6,304.1,7.2), (308.2,6.0,313.2,6.5,314.9,10.0),
 (320.4,5.9,326.6,10.1,322.6,16.4), (328.5,16.1,328.2,26.9,321.0,30.2),
 (327.3,30.2,328.1,40.2,322.8,43.5), (325.4,44.8,326.2,48.2,324.1,51.1),
 (329.4,55.5,326.2,65.7,319.8,67.2), (325.2,67.9,326.3,74.1,322.7,77.1),
 (327.6,78.4,327.4,84.3,323.2,88.7)], lifts=(39, 113, 202, 256, 287, 359))
# Lower hem, returning up the left side to the other point of the star.
stroke((318.5,93.2), [
 (316.9,96.1,312.2,97.7,309.5,93.0), (306.5,97.2,296.7,97.8,292.6,93.7),
 (290.1,95.3,286.6,95.6,284.4,92.1), (279.7,96.8,270.1,98.5,264.7,94.5),
 (259.5,96.2,254.9,95.8,252.7,92.5), (250.5,95.9,245.4,96.4,242.3,94.0),
 (237.6,98.1,225.3,97.3,222.7,92.1), (220.9,95.0,216.3,95.8,213.5,93.4),
 (207.1,97.3,199.1,97.8,194.3,93.2), (190.3,95.7,185.3,96.1,182.6,92.4),
 (178.5,97.6,166.8,98.2,161.2,94.1), (158.3,96.4,153.7,95.6,152.6,93.1),
 (150.1,95.2,145.2,95.4,142.5,92.2), (136.1,97.2,126.2,98.2,121.8,93.8),
 (117.5,96.1,111.7,96.0,109.4,92.6), (106.8,95.5,101.6,96.3,98.7,94.3),
 (90.4,98.5,83.0,96.9,80.2,92.1), (75.7,96.4,68.3,96.2,65.1,93.5),
 (64.0,95.1,61.6,95.5,60.2,93.0), (59.0,95.8,56.0,96.0,54.8,92.7),
 (51.0,97.7,39.0,97.9,34.6,93.1),
 (31.6,96.1,25.7,95.7,24.2,92.5), (20.2,96.9,14.9,96.4,13.6,92.0),
 (7.5,95.1,4.3,87.6,9.6,83.8), (4.8,82.6,4.2,74.5,11.2,70.1),
 (5.7,69.5,4.8,63.1,8.5,59.2), (3.1,53.4,5.4,43.0,12.2,41.3),
 (7.2,40.9,5.9,35.1,9.5,31.7), (4.2,28.8,5.3,21.5,9.4,18.3)], phase=1.2, lifts=(36, 111, 194, 246, 286, 370))
# A little wonky, rounded five-point star. Left corner clearance tapers below x=16.
stroke((10.5,5.2), [(10.9,4.7,11.4,5.0,11.8,5.9),(12.3,7.0,12.5,8.0,13.1,8.8),
 (14.2,8.8,16.8,8.8,17.3,9.1),(17.1,9.2,14.4,10.5,13.9,11.7),
 (14.2,13.3,15.1,15.6,14.7,16.2),(14.3,16.7,11.7,14.5,10.9,14.5),
 (10.1,15.2,8.0,18.7,7.4,18.4),(6.9,18.1,7.9,14.2,8.0,12.7),
 (7.1,11.8,5.1,10.9,5.1,10.2),(5.2,9.7,8.3,9.9,9.3,9.4),(9.7,8.6,10.1,6.2,10.5,5.2)], (1.35,.17))
# Four-point glint; a different silhouette and stroke weight than the star.
stroke((323.3,86.6), [(323.4,89.5,324.5,90.8,327.0,91.3),(324.3,92.2,323.3,93.0,322.7,96.6),
 (322.2,94.3,321.8,93.2,318.0,93.1),(320.9,91.9,322.1,90.6,323.3,86.6)], (1.24,.18))

alpha = mask.resize((332,102), Image.Resampling.BOX)
result = Image.new('RGBA', alpha.size, (65,43,41,0)); result.putalpha(alpha)
result.save(Path(__file__).with_name('border.png'))
