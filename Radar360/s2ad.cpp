
const int IR = 2;
const int BUZZER = 3;

const int DETECTED_LEVEL = LOW;

const unsigned long SEND_INTERVAL = 50;
const unsigned long DEBOUNCE_TIME = 30;

int stableValue = HIGH;
int candidateValue = HIGH;

unsigned long candidateSince = 0;
unsigned long lastSend = 0;
unsigned long detectionCount = 0;

bool previousDetected = false;

void setup() {
    pinMode(IR, INPUT);
    pinMode(BUZZER, OUTPUT);

    Serial.begin(9600);

    stableValue = digitalRead(IR);
    candidateValue = stableValue;
    candidateSince = millis();

    Serial.println("IR_SYSTEM_READY");
}

void loop() {
    unsigned long now = millis();

    int rawValue = digitalRead(IR);

    // Debounce the sensor
    if (rawValue != candidateValue) {
        candidateValue = rawValue;
        candidateSince = now;
    }

    if (now - candidateSince >= DEBOUNCE_TIME) {
        stableValue = candidateValue;
    }

    bool detected = (stableValue == DETECTED_LEVEL);

    // Count new detection events
    if (detected && !previousDetected) {
        detectionCount++;
    }

    previousDetected = detected;

    digitalWrite(BUZZER, detected ? HIGH : LOW);

    // Send sensor information to Python
    if (now - lastSend >= SEND_INTERVAL) {
        Serial.print("IR,");
        Serial.print(stableValue);
        Serial.print(",");
        Serial.print(detected ? 1 : 0);
        Serial.print(",");
        Serial.print(detectionCount);
        Serial.print(",");
        Serial.println(now);

        lastSend = now;
    }
}
