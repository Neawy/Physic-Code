 
 const int IR = 2;
  const int buzzer = 3;

void setup(){
  pinMode(IR, INPUT);
  pinMode(buzzer, OUTPUT);
}

void loop(){
  
  if(digitalRead(IR) == LOW){
    digitalWrite(buzzer, HIGH);
  }

  else {
    digitalWrite(buzzer, LOW);
  }

}