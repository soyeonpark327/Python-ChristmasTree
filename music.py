# 배경음악(크리스마스 캐롤)을 만들어 트는 파일
# 음악 파일이 없어도 되도록, 저작권이 끝난 캐롤 멜로디를 numpy로 직접 합성한다.
# 같은 폴더에 carol.mp3 / carol.ogg / carol.wav 가 있으면 그 파일을 대신 튼다.
import os

import numpy as np
import pygame

RATE = 44100                 # 1초에 소리 샘플 수
BPM = 150                    # 빠르기 (1분에 몇 박)
VOLUME = 0.5

# 계이름 -> 피아노 건반 번호(MIDI). 예: "E5" = 높은 미
NOTES = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5,
         "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10, "B": 11}

# (음, 박자) 목록. "-" 는 쉼표
JINGLE_BELLS = [
    ("E5", 1), ("E5", 1), ("E5", 2), ("E5", 1), ("E5", 1), ("E5", 2),
    ("E5", 1), ("G5", 1), ("C5", 1.5), ("D5", 0.5), ("E5", 4),
    ("F5", 1), ("F5", 1), ("F5", 1.5), ("F5", 0.5), ("F5", 1), ("E5", 1), ("E5", 1), ("E5", 0.5), ("E5", 0.5),
    ("E5", 1), ("D5", 1), ("D5", 1), ("E5", 1), ("D5", 2), ("G5", 2),
    ("E5", 1), ("E5", 1), ("E5", 2), ("E5", 1), ("E5", 1), ("E5", 2),
    ("E5", 1), ("G5", 1), ("C5", 1.5), ("D5", 0.5), ("E5", 4),
    ("F5", 1), ("F5", 1), ("F5", 1.5), ("F5", 0.5), ("F5", 1), ("E5", 1), ("E5", 1), ("E5", 0.5), ("E5", 0.5),
    ("G5", 1), ("G5", 1), ("F5", 1), ("D5", 1), ("C5", 4), ("-", 2),
]

WE_WISH_YOU = [
    ("D5", 1),
    ("G5", 1), ("G5", 0.5), ("A5", 0.5), ("G5", 0.5), ("F#5", 0.5), ("E5", 1), ("E5", 1), ("E5", 1),
    ("A5", 1), ("A5", 0.5), ("B5", 0.5), ("A5", 0.5), ("G5", 0.5), ("F#5", 1), ("D5", 1), ("D5", 1),
    ("B5", 1), ("B5", 0.5), ("C6", 0.5), ("B5", 0.5), ("A5", 0.5), ("G5", 1), ("E5", 1), ("D5", 0.5), ("D5", 0.5),
    ("E5", 1), ("A5", 1), ("F#5", 1), ("G5", 3), ("-", 2),
]

SILENT_NIGHT = [
    ("G5", 1.5), ("A5", 0.5), ("G5", 1), ("E5", 3),
    ("G5", 1.5), ("A5", 0.5), ("G5", 1), ("E5", 3),
    ("D6", 2), ("D6", 1), ("B5", 3), ("C6", 2), ("C6", 1), ("G5", 3),
    ("A5", 2), ("A5", 1), ("C6", 1.5), ("B5", 0.5), ("A5", 1),
    ("G5", 1.5), ("A5", 0.5), ("G5", 1), ("E5", 3),
    ("A5", 2), ("A5", 1), ("C6", 1.5), ("B5", 0.5), ("A5", 1),
    ("G5", 1.5), ("A5", 0.5), ("G5", 1), ("E5", 3),
    ("D6", 2), ("D6", 1), ("F6", 1.5), ("D6", 0.5), ("B5", 1),
    ("C6", 3), ("E6", 3), ("C6", 1), ("G5", 1), ("E5", 1), ("G5", 1.5), ("F5", 0.5), ("D5", 1),
    ("C5", 6), ("-", 3),
]

SONGS = [JINGLE_BELLS, WE_WISH_YOU, SILENT_NIGHT]


def frequency(name):
    """'A5' 같은 이름을 진동수(Hz)로 바꾼다."""
    midi = NOTES[name[:-1]] + 12 * (int(name[-1]) + 1)
    return 440 * 2 ** ((midi - 69) / 12)


def bell(freq, seconds):
    """종소리처럼 '띵~' 하고 작아지는 소리를 만든다."""
    t = np.arange(int(RATE * seconds)) / RATE
    tone = (np.sin(2 * np.pi * freq * t)
            + 0.5 * np.sin(2 * np.pi * freq * 2 * t) * np.exp(-t * 6)
            + 0.25 * np.sin(2 * np.pi * freq * 3 * t) * np.exp(-t * 9)
            + 0.3 * np.sin(2 * np.pi * freq / 2 * t))          # 한 옥타브 아래 받침소리
    envelope = np.exp(-t * 3) * np.minimum(1, t * 200)        # 빠르게 커졌다 천천히 줄어든다
    return tone * envelope


def make_song(song, bpm):
    beat = 60 / bpm
    parts = []
    for name, beats in song:
        seconds = beats * beat
        if name == "-":
            parts.append(np.zeros(int(RATE * seconds)))
        else:
            parts.append(bell(frequency(name), seconds))
    return np.concatenate(parts)


def make_medley():
    """캐롤 세 곡을 이어 붙인 하나의 소리를 만든다. (고요한 밤은 천천히)"""
    songs = [make_song(JINGLE_BELLS, BPM), make_song(WE_WISH_YOU, BPM * 0.9),
             make_song(SILENT_NIGHT, BPM * 0.6)]
    wave = np.concatenate(songs)
    wave = wave / np.abs(wave).max() * 0.8
    sound = (wave * 32767).astype(np.int16)
    return np.column_stack([sound, sound])                    # 왼쪽/오른쪽 스피커


def start_music():
    """음악을 무한 반복으로 튼다. 실패해도 트리는 계속 돌아가게 한다."""
    try:
        for file in ("carol.mp3", "carol.ogg", "carol.wav"):
            if os.path.exists(file):
                pygame.mixer.music.load(file)
                pygame.mixer.music.set_volume(VOLUME)
                pygame.mixer.music.play(-1)
                return pygame.mixer.music
        sound = pygame.sndarray.make_sound(make_medley())
        sound.set_volume(VOLUME)
        sound.play(-1)
        return sound
    except pygame.error as error:
        print("음악을 틀 수 없어요:", error)
        return None


def toggle_mute(music):
    if music is None:
        return
    music.set_volume(0 if music.get_volume() > 0 else VOLUME)
