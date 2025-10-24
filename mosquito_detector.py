import cv2
from ultralytics import YOLO
from ultralytics.utils.plotting import Annotator, colors
# import rospy  # Uncomment when we'll use real ROS
# from std_msgs.msg import Float32MultiArray  # Example ROS message for coordinates

# ---------- Configurations ----------
VIDEO_SOURCE = "mosquitoes.mp4"  # Set to 0 for camera, or path for video file
USE_CAMERA = False  # Toggle input between camera and video
GENERATE_VIDEO = True  # Toggle video output generation
OUTPUT_VIDEO_PATH = "output_mosquito_detection.mp4"

# ---------- YOLO model ----------
model = YOLO("yolo_mosquito.pt")  # Assume pretrained mosquito detection model

# ---------- Video capture setup ----------
cap = cv2.VideoCapture(0 if USE_CAMERA else VIDEO_SOURCE)
assert cap.isOpened(), "Error opening video source"

frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
fps = cap.get(cv2.CAP_PROP_FPS) or 20  # default to 20 if fps unavailable

# ---------- Video writer function ----------
def create_video_writer():
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    return cv2.VideoWriter(OUTPUT_VIDEO_PATH, fourcc, fps, (frame_width, frame_height))

out_writer = create_video_writer() if GENERATE_VIDEO else None

# ---------- ROS simulation: coordinate memory (for demonstration only) ----------
# In real ROS, you'd initialize rospy node and publishers/subscribers
# rospy.init_node('mosquito_detector')
# coord_pub = rospy.Publisher('/mosquito_coords', Float32MultiArray, queue_size=10)
coordinate_memory = {"x": None, "y": None, "z": 0}  # z fixed or computed from size

# ---------- Detection loop ----------
while cap.isOpened():
    success, frame = cap.read()
    if not success:
        break

    results = model.track(frame, persist=True)  # Track detections across frames
    annotator = Annotator(frame)

    for r in results:
        boxes = r.boxes.xyxy.cpu().numpy()
        confs = r.boxes.conf.cpu().numpy()
        cls_ids = r.boxes.cls.cpu().numpy()
        ids = r.boxes.id.cpu().numpy() if r.boxes.id is not None else [-1] * len(boxes)

        for box, conf, cls_id, obj_id in zip(boxes, confs, cls_ids, ids):
            x1, y1, x2, y2 = box
            center_x = int((x1 + x2) / 2)
            center_y = int((y1 + y2) / 2)

            # Print coordinates of detected mosquito
            print(f"ID {obj_id}: Mosquito detected at (X={center_x}, Y={center_y}) with confidence {conf:.2f}")

            # Simulate storing coordinates in memory or publishing over ROS
            coordinate_memory["x"] = center_x
            coordinate_memory["y"] = center_y
            # coordinate_memory["z"] could be fixed or derived from bounding box size
            
            # Real ROS publishing example (commented out)
            # msg = Float32MultiArray(data=[center_x, center_y, coordinate_memory["z"]])
            # coord_pub.publish(msg)

            label = f"Mosquito {conf:.2f}"
            annotator.box_label(box, label=label, color=colors(int(cls_id), True))

    frame = annotator.result()

    if GENERATE_VIDEO:
        out_writer.write(frame)

    cv2.imshow("Mosquito Detection", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
if GENERATE_VIDEO:
    out_writer.release()
cv2.destroyAllWindows()
