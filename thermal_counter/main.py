import cv2

from src import r
from src import config as cfg

from src.counter import PeopleCounter
from src.detection import YoLov5TRT
from src.tracking import Sort
from src.utils import draw_bbox, stream_to_app, startup_info
from src.thermal_cameras.lepton import Lepton


def main():
    model = YoLov5TRT()
    counter = PeopleCounter()
    tracker = Sort(max_age=cfg['tracker_params']['max_age'],
                   min_hits=cfg['tracker_params']['min_hits'],
                   iou_threshold=cfg['tracker_params']['track_iou_th'])

    pubsub = r.pubsub(ignore_subscribe_messages=True)
    pubsub.subscribe("update_counter")

    startup_info()

    with Lepton(camid=cfg['camera_device']['source']) as cam:
        while True:
            frame = cam.grab()[:-2, :]
            frame = frame.reshape(120, 160)
            image = cv2.normalize(frame, None, 0, 255, cv2.NORM_MINMAX, dtype=cv2.CV_8U)
            image_gray = cv2.merge([image, image, image])
            image_color = cv2.applyColorMap(image, cv2.COLORMAP_INFERNO)

            # Detect and track people
            predictions = model.infer(image_gray)
            predictions = tracker.update(predictions)
            for pred in predictions:
                if len(pred):
                    bbox = pred[:4]
                    person_id = int(pred[4])
                    counter.update_state(person_id, bbox)
                    draw_bbox(image_color, bbox, person_id)
            counter.age_all_objects()
            stream_to_app(image_color)


if __name__ == "__main__":  
    main()
