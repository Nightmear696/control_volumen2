import cv2
import time
from HandTrackingModule import handDetector
from VolumeHandControl import VolumeController
from dao.mongodb_dao import MongoDBDAO
from models.session import Session
from models.volume_event import VolumeEvent

def main():
    wCam, hCam = 640, 480
    cap = cv2.VideoCapture(0)
    cap.set(3, wCam)
    cap.set(4, hCam)

    detector = handDetector(detectionCon=0.7)
    vol_ctrl = VolumeController()
    db_dao = MongoDBDAO()

    # Iniciamos la sesión
    current_session = Session()

    volBar = 400
    volPer = vol_ctrl.get_volume_percentage()
    last_vol_registered = vol_ctrl.get_current_volume()
    
    while True:
        success, img = cap.read()
        if not success:
            break

        img = detector.findHands(img)
        lmList = detector.findPosition(img, draw=False)

        if len(lmList) != 0:
            fingers = detector.fingersUp()
            
            # Condición de aplicar solo si el meñique (índice 4) está bajado
            menique_bajado = (fingers[4] == 0)

            # Distancia entre el pulgar (puntero 4) y el índice (puntero 8)
            distance, img, lineInfo = detector.findDistance(4, 8, img)

            if menique_bajado:
                new_vol, volBar, volPer = vol_ctrl.set_volume_by_distance(distance)
                
                # Círculo visual verde para indicar que se está modificando el volumen
                cv2.circle(img, (lineInfo[4], lineInfo[5]), 15, (0, 255, 0), cv2.FILLED)

                # Persistencia en BD si el cambio es sustancial para no saturar
                if abs(new_vol - last_vol_registered) > 1.0:
                    vol_event = VolumeEvent(last_vol_registered, new_vol, distance)
                    db_dao.insert_volume_event(vol_event)
                    last_vol_registered = new_vol

        # Dibujo de la barra de volumen en la interfaz (Vista)
        cv2.rectangle(img, (50, 150), (85, 400), (0, 255, 0), 3)
        cv2.rectangle(img, (50, int(volBar)), (85, 400), (0, 255, 0), cv2.FILLED)
        cv2.putText(img, f'{int(volPer)} %', (40, 450), cv2.FONT_HERSHEY_COMPLEX,
                    1, (0, 255, 0), 3)

        # Indicador visual del estado de la base de datos
        db_status = "DB: OK" if db_dao.connected else "DB: --"
        color_status = (0, 255, 0) if db_dao.connected else (0, 0, 255)
        cv2.putText(img, db_status, (450, 50), cv2.FONT_HERSHEY_COMPLEX,
                    1, color_status, 3)

        cv2.imshow("Control de Volumen - MVC", img)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    # Al cerrar con 'q', cerramos la sesión y la enviamos a la BD
    current_session.end_session()
    db_dao.insert_session(current_session)

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()