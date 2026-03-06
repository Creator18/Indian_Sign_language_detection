import os
import cv2
import time
import os

cap = cv2.VideoCapture(0)
directory = r'C:\Users\HP\Documents\SignLanguageDetectionUsingML_New\SignLanguageDetectionUsingML-main\Image'
# List of words to capture
words_to_capture = [
    'are'
]

# Initialize count for each wordq
count = {word: 0 for word in words_to_capture}

# Create folders for each word if they don't exist
for word in words_to_capture:
    word_directory = os.path.join(directory, word)
    if not os.path.exists(word_directory):
        os.makedirs(word_directory)

current_word_index = 0

while current_word_index < len(words_to_capture):
    word = words_to_capture[current_word_index]
    print(f"Capturing images for: {word}")
    
    # Print options menu
    print("Options:")
    print("Press ' ' to capture images for the current word")
    print("Press 'n' to capture images for the next word")
    print("Press 'q' to terminate the process")

    # Capture images for the current word
    while True:
        _, frame = cap.read()
        
        # Display frame and ROI
        cv2.rectangle(frame, (0, 50), (300, 400), (255, 255, 255), 2)  # Larger cropping box
        cv2.imshow("data", frame)
        cv2.imshow("ROI", frame[0:300, 50:400])  # Larger cropping area
        
        # Capture ROI image when space bar key is pressed
        interrupt = cv2.waitKey(5)
        if interrupt & 0xFF == ord(' '):
            while count[word] < 30:
                _, frame = cap.read()  # Capture frame from live video feed
                roi = frame[0:300, 50:400]  # Larger cropping area
                # Store image with count as filename
                cv2.imwrite(f"{directory}/{word}/{count[word]}.png", roi)
                count[word] += 1
                print(f"Image {count[word] - 1} captured for {word}")
            
            print(f"30 images captured for {word}")
            break

        if interrupt & 0xFF == ord('n'):
            current_word_index += 1
            break
        
        # Quit the program when 'q' key is pressed
        elif interrupt & 0xFF == ord('q'):
            break
    
    if interrupt & 0xFF == ord('q'):
        break
    
    # Move to the next word when 'n' key is pressed
    while True:
        interrupt = cv2.waitKey(10)
        if interrupt & 0xFF == ord('n'):
            current_word_index += 1
            break
        elif interrupt & 0xFF == ord('q'):
            break

print("Capture complete!")
cap.release()
cv2.destroyAllWindows()
