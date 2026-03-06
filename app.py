from function import *
from keras.utils import to_categorical
from keras.models import model_from_json
from keras.layers import LSTM, Dense
from keras.callbacks import TensorBoard
import os
import cv2
import time
from tkinter import *

# Load the model
json_file = open("model.json", "r")
model_json = json_file.read()
json_file.close()
model = model_from_json(model_json)
model.load_weights("model.h5")

# Define colors
bg_color = "#222222"
button_color = "#4CAF50"
button_hover_color = "#45a049"
font_color = "#FFFFFF"

# New detection variables
sequence = []
sentence = []
accuracy = []
predictions = []
threshold = 0.8 

# Function to start detection
def start_detection():
    detect()

# Function to detect sign language
def detect():
    global sequence, sentence, accuracy

    cap = cv2.VideoCapture(0)

    with mp_hands.Hands(
        model_complexity=0,
        min_detection_confidence=0.5,
        min_tracking_confidence=0.5) as hands:
        
        detected_words = ['<s>']
        last_detection_time = time.time()
        last_word_time = {}

        while cap.isOpened():
            ret, frame = cap.read()

            cropframe = frame[40:400, 0:300]
            frame = cv2.rectangle(frame, (0, 40), (300, 400), 255, 2)
            image, results = mediapipe_detection(cropframe, hands)
            
            keypoints = extract_keypoints(results)
            sequence.append(keypoints)
            sequence = sequence[-30:]

            try: 
                if len(sequence) == 30:
                    res = model.predict(np.expand_dims(sequence, axis=0))[0]
                    predictions.append(np.argmax(res))
                    
                    if np.unique(predictions[-10:])[0] == np.argmax(res): 
                        if res[np.argmax(res)] > threshold: 
                            if len(sentence) > 0: 
                                if actions[np.argmax(res)] != sentence[-1]:
                                    if time.time() - last_word_time.get(actions[np.argmax(res)], 0) >= 2:
                                        sentence.append(actions[np.argmax(res)])
                                        accuracy.append(str(res[np.argmax(res)]*100))
                                        last_word_time[actions[np.argmax(res)]] = time.time()
                            else:
                                sentence.append(actions[np.argmax(res)])
                                accuracy.append(str(res[np.argmax(res)]*100)) 

                    if len(sentence) > 1: 
                        sentence = sentence[-1:]
                        accuracy = accuracy[-1:]
                    
                    # Update detected word and accuracy labels
                    translation_label.config(text="Translation: " + ' '.join(sentence))

            except Exception as e:
                pass
                
            cv2.rectangle(frame, (0, 0), (300, 40), (245, 117, 16), -1)
            cv2.putText(frame, "Output: -" + ' '.join(sentence) + ''.join(accuracy), (3, 30), 
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2, cv2.LINE_AA)
            
            current_time = time.time()
            detected_word = ' '.join(sentence)
            if detected_words[-1] != detected_word:
                detected_words.append(detected_word)

            cv2.imshow('OpenCV Feed', frame)

            if cv2.waitKey(10) & 0xFF == ord('q'):
                detected_words = detected_words[2:]
                x = ' '.join(detected_words)
                translation_label.config(text="Translation: " + x)
                print(x)
                break

        cap.release()
        cv2.destroyAllWindows()

# Create the Tkinter window
root = Tk()
root.title("Sign Language Detection")
root.geometry("600x200")  # Smaller height
root.configure(bg=bg_color)

# Define the label
translation_label = Label(root, text="Translation: ", padx=10, pady=5, font=("Helvetica", 12, "bold"), bg=bg_color, fg=font_color)
translation_label.pack()

# Create a button to start the detection
start_button = Button(root, text="Start Detection", command=start_detection, padx=10, pady=5, font=("Helvetica", 12, "bold"), bg=button_color, fg=font_color, bd=0, relief="flat", activebackground=button_hover_color, activeforeground=font_color, borderwidth=3, highlightthickness=2)
start_button.pack(side=BOTTOM, pady=10, padx=10)

# Run the Tkinter event loop
root.mainloop()
