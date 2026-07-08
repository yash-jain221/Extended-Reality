import cv2
import time
import mediapipe as mp
import sys


INPUT_SOURCE = "input_video_old.mp4" 
OUTPUT_FILE  = "output_annotated_old.avi"
MAX_FACES    = 5                   

if INPUT_SOURCE == 0:
    cap = cv2.VideoCapture(0)
else:
    cap = cv2.VideoCapture(INPUT_SOURCE)

if not cap.isOpened():
    print(f"ERROR: Cannot open source: {INPUT_SOURCE}")
    sys.exit()

frame_width  = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
fps_input    = cap.get(cv2.CAP_PROP_FPS) or 30

fourcc = cv2.VideoWriter_fourcc(*'XVID')
out    = cv2.VideoWriter(OUTPUT_FILE, fourcc, fps_input, (frame_width, frame_height))

print(f"Writing output to: {OUTPUT_FILE} at {fps_input:.1f} FPS")

currentTime  = 0
previousTime = 0

mp_drawing        = mp.solutions.drawing_utils
mp_drawing_styles = mp.solutions.drawing_styles
mp_face_mesh      = mp.solutions.face_mesh

FACE_COLORS = [
    (255, 255, 255),  # White
    (0,   255, 255),  # Cyan
    (255, 165,   0),  # Orange
    (255,   0, 255),  # Magenta
    (0,   255,   0),  # Green
]

with mp_face_mesh.FaceMesh(
    max_num_faces=MAX_FACES,         
    refine_landmarks=True,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
) as face_mesh:

    while cap.isOpened():
        success, image = cap.read()
        if not success:
            print("End of video or empty frame.")
            break   

        image.flags.writeable = False
        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        results   = face_mesh.process(image_rgb)

        image.flags.writeable = True

        
        if results.multi_face_landmarks:
            for idx, face_landmarks in enumerate(results.multi_face_landmarks):
                color       = FACE_COLORS[idx % len(FACE_COLORS)]
                drawingSpec = mp_drawing.DrawingSpec(color=color, thickness=1, circle_radius=1)

                mp_drawing.draw_landmarks(
                    image=image,
                    landmark_list=face_landmarks,
                    connections=mp_face_mesh.FACEMESH_TESSELATION,
                    landmark_drawing_spec=drawingSpec,
                    connection_drawing_spec=drawingSpec
                )

                h, w, _ = image.shape
                nose_tip = face_landmarks.landmark[1]
                cx, cy   = int(nose_tip.x * w), int(nose_tip.y * h)
                cv2.putText(image, f"Face {idx+1}", (cx - 30, cy - 20),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

       
        currentTime  = time.time()
        fps          = 1 / (currentTime - previousTime) if previousTime > 0 else 0
        previousTime = currentTime

        cv2.putText(image, f"{int(fps)} FPS | Faces: {len(results.multi_face_landmarks) if results.multi_face_landmarks else 0}",
                    (10, 40), cv2.FONT_HERSHEY_COMPLEX, 0.9, (0, 255, 0), 2)

        
        out.write(image)

        cv2.imshow('Face Mesh - Multi Face', image)
        if cv2.waitKey(5) & 0xFF == 27:   
            break

cap.release()
out.release()   
cv2.destroyAllWindows()
print("Output saved.")
