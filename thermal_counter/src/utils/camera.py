import numpy as np
import cv2

from src import r


def generator():
    pubsub = r.pubsub(ignore_subscribe_messages=True)
    pubsub.subscribe("frame_lepton")
    while True:
        message = pubsub.get_message(timeout=1)
        if not message:
            continue

        frame = np.frombuffer(message["data"], dtype=np.uint16).reshape(120, 160)  # temperatures in Kelvin
        image = cv2.normalize(frame, None, 0, 255, cv2.NORM_MINMAX, dtype=cv2.CV_8U)
        image_gray = cv2.merge([image, image, image])
        image_color = cv2.applyColorMap(image, cv2.COLORMAP_INFERNO)

        yield image_gray, image_color


def stream_to_app(image):
    _, buf = cv2.imencode(".jpg", image)
    r.publish("stream_counter", buf.tobytes())
