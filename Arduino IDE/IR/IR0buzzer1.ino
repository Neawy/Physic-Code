
const int IR = 2;
const int bz = 7;

void setup(){
    pinMode(IR, INPUT);
    pinMode(bz, OUTPUT);
}

void loop(){
    if (digitalRead(IR) == HIGH){

        digitalWrite(bz, LOW);
            } else {
                digitalWrite(bz, HIGH);
            }
            delay(100);
}
