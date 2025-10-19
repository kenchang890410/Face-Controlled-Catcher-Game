import os
import random
import cv2
from cvzone.FaceMeshModule import FaceMeshDetector
import cvzone
import numpy as np

cap = cv2.VideoCapture(0)
cap.set(3, 1280)
cap.set(4, 720)

detector = FaceMeshDetector(maxFaces=1)
idList = [0, 17, 78, 292]

# import images
folderEatable = 'eatable'
listEatable = os.listdir(folderEatable)
eatables = []
for object in listEatable:
    eatables.append(cv2.imread(f'{folderEatable}/{object}', cv2.IMREAD_UNCHANGED))
    

folderNonEatable = 'noneatable'
listNonEatable = os.listdir(folderNonEatable)
nonEatables = []
for object in listNonEatable:
    nonEatables.append(cv2.imread(f'{folderNonEatable}/{object}', cv2.IMREAD_UNCHANGED))

folderHeart = 'heart'
listHeart = os.listdir(folderHeart)
Hearts = []
for object in listHeart:
    Hearts.append(cv2.imread(f'{folderHeart}/{object}', cv2.IMREAD_UNCHANGED))

currentObject = eatables[random.randint(0, len(eatables)-1)]
currentObject2 = nonEatables[random.randint(0, len(nonEatables)-1)]
currentObject3 = Hearts[2]

pos1 = [300, 0]
pos2 = [600, 0]
speed = 10
count = 0
global isEatable
isEatable = True

global isEatable2
isEatable2 = False

gameOver = False

heart = 3

def resetObject(currentObject,pos):
    pos[0] = random.randint(100, 1180)
    pos[1] = 0
    randNo = random.randint(0, 2)  # change the ratio of eatables/ non-eatables
    if randNo == 0:
        currentObject = nonEatables[random.randint(0, len(nonEatables)-1)]
        isEatable = False
    else:
        currentObject = eatables[random.randint(0, len(eatables)-1)]
        isEatable = True

    return currentObject,pos,isEatable


while True:
    success, img = cap.read()

    img = cv2.flip(img,1)

    if gameOver is False:
        img, faces = detector.findFaceMesh(img, draw=False)

        img = cvzone.overlayPNG(img, currentObject3, (880,0))

        img = cvzone.overlayPNG(img, currentObject, pos1)
        pos1[1] += speed+((count//10)*5)

        if pos1[1] > 570 :
            currentObject,pos1,isEatable = resetObject(currentObject,pos1)
            
        img = cvzone.overlayPNG(img, currentObject2, pos2)
        pos2[1] += speed+((count//10)*5)

        if pos2[1] > 570 :
            currentObject2,pos2,isEatable2 = resetObject(currentObject2,pos2)

        if faces:
            face = faces[0]

            up = face[idList[0]]
            down = face[idList[1]]

            upDown, _ = detector.findDistance(face[idList[0]], face[idList[1]])
            leftRight, _ = detector.findDistance(face[idList[2]], face[idList[3]])

            ## Distance of the Object
            cx, cy = (up[0] + down[0]) // 2, (up[1] + down[1]) // 2
            distMouthObject, _ = detector.findDistance((cx, cy), (pos1[0] + 50, pos1[1] + 50))

            distMouthObject2, _ = detector.findDistance((cx, cy), (pos2[0] + 50, pos2[1] + 50))

            # Lip opened or closed
            ratio = int((upDown / leftRight) * 100)
            if ratio > 60:
                mouthStatus = "Open"
            else:
                mouthStatus = "Closed"
            cv2.putText(img, mouthStatus, (0, 50), cv2.FONT_HERSHEY_COMPLEX, 2, (0, 0, 255), 5)

            if distMouthObject < 100 and ratio > 60:
                if isEatable:
                    if np.array_equal(currentObject,eatables[len(eatables)-1]) : 
                        currentObject,pos1,isEatable = resetObject(currentObject,pos1)
                        count += 2
                    else : 
                        currentObject,pos1,isEatable = resetObject(currentObject,pos1)
                        count += 1
                else:
                    heart -= 1
                    if heart == 0 : 
                        gameOver = True
                        continue
                    currentObject3 = Hearts[heart-1]
                    img = cvzone.overlayPNG(img, currentObject3, (880,0))
                    currentObject,pos1,isEatable = resetObject(currentObject,pos1)

            if distMouthObject2 < 100 and ratio > 60:
                if isEatable2:
                    if np.array_equal(currentObject2,eatables[len(eatables)-1]) : 
                        currentObject2,pos2,isEatable2 = resetObject(currentObject2,pos2)
                        count += 2
                    else : 
                        currentObject2,pos2,isEatable2 = resetObject(currentObject2,pos2)
                        count += 1
                else:
                    heart -= 1
                    if heart == 0 : 
                        gameOver = True
                        continue
                    currentObject3 = Hearts[heart-1]
                    img = cvzone.overlayPNG(img, currentObject3, (880,0))
                    currentObject2,pos2,isEatable2 = resetObject(currentObject2,pos2)
                    
        cv2.putText(img, str(count), (0, 100), cv2.FONT_HERSHEY_COMPLEX, 2, (0, 0, 255), 5)
    else:
        cv2.putText(img, "Game Over", (300, 400), cv2.FONT_HERSHEY_PLAIN, 7, (0, 0, 255), 10)
        cv2.putText(img, "score: "+str(count), (450, 500), cv2.FONT_HERSHEY_PLAIN, 5, (0, 0, 255), 5)

    cv2.imshow("Image", img)
    key = cv2.waitKey(1)

    if key == ord('r'):
        currentObject,pos1,isEatable = resetObject(currentObject,pos1)
        currentObject2,pos2,isEatable2 = resetObject(currentObject2,pos2)
        gameOver = False
        heart = 3
        currentObject3 = Hearts[heart-1]
        img = cvzone.overlayPNG(img, currentObject3, (880,0))
        count = 0
    elif cv2.waitKey(5) & 0xFF == 27:
        break