from random import randint
from datetime import datetime
import cv2

from src import r

RANDOM_COLOR_PALETTE = [(randint(0, 255), randint(0, 255), randint(0, 255)) for _ in range(100)]


def split_bbox(bbox):
    return int(bbox[0]), int(bbox[1]), int(bbox[2]), int(bbox[3])


def draw_bbox(image, bbox, id, disp_id=False, rescale=1):
    xmin, ymin, xmax, ymax = split_bbox(bbox)
    color = RANDOM_COLOR_PALETTE[id]
    cv2.rectangle(image, (xmin*rescale,ymin*rescale), (xmax*rescale,ymax*rescale), color, 1)
    if disp_id:
        put_text(image, f'Person {id}', (xmin*rescale, ymin*rescale-5), color)


def put_text(image, text, pos, color=None):
    if not color:
        color = (255, 255, 255)
    cv2.putText(image, text=text, org=pos, fontFace=cv2.FONT_HERSHEY_SIMPLEX,
                color=color, fontScale=0.5)


def bbox_to_coords(bbox) -> tuple:
    # Compute center of bbox
    x1, y1, x2, y2 = split_bbox(bbox)
    x = x1 + (x2-x1)/2
    y = y1 + (y2-y1)/2
    return x, y


def get_lines(loc):
    # loc - line localisation, in % of image
    # if loc==50% and lines==2, lines localization is fixed to +- 45% to provide a space (10%) between them
    loc = 100 - loc  # front end app counts backwards...
    
    IMAGE_W, IMAGE_H = 160, 120
    middle_line = int(IMAGE_H * loc * 0.01)

    if loc <= 45:
        upper_line = int(IMAGE_H * loc * 0.01)
        lower_line = IMAGE_H - upper_line
    elif loc >= 55:
        lower_line = int(IMAGE_H * loc * 0.01)
        upper_line = IMAGE_H - lower_line
    else:
        upper_line = int(IMAGE_H * 0.45)
        lower_line = IMAGE_H - upper_line
    return middle_line, upper_line, lower_line


def startup_info():
    now = datetime.now()
    date_time = now.strftime("%A, %d.%m.%Y %H:%M")
    r.hset("general", "start", date_time)
