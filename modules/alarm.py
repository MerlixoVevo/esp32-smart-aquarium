# alarm.py
import time

class Alarm:
    def __init__(self, buzzer_pin):
        self.buzzer = buzzer_pin
        self.alarm_active = False
        self.alarm_ack = False
        self.warning_mode = False
        self.beep_start_time = None
        self.DAY_BEEP_MS = 30_000   # 30 sekund cez deň
        self.NIGHT_BEEP_MS = 1_000  # 1 sekunda v noci

    def update_alarm(self, kvapka_value):
        """
        Aktualizuje stav alarmu na základe hodnoty senzora kvapky
        """
        if kvapka_value == 1:
            self.alarm_active = True
        else:
            self.alarm_active = False
            self.alarm_ack = False

        # Warning mode = alarm je aktívny a nebol potvrdený
        self.warning_mode = self.alarm_active and not self.alarm_ack

    def acknowledge(self):
        """
        Pouzivatel potvrdil alarm
        """
        if self.warning_mode:
            self.alarm_ack = True
            self.warning_mode = False

    def handle_buzzer(self, current_hour):
        """
        Spusta alebo vypina buzzer podla warning_mode a casu
        """
        if self.warning_mode:
            beep_duration = self.NIGHT_BEEP_MS if (22 <= current_hour or current_hour < 6) else self.DAY_BEEP_MS
            if self.beep_start_time is None:
                self.beep_start_time = time.ticks_ms()
                self.buzzer.value(0)  # zapni 
            elif time.ticks_diff(time.ticks_ms(), self.beep_start_time) >= beep_duration:
                self.buzzer.value(1)  # vypni 
        else:
            self.buzzer.value(1)
            self.beep_start_time = None