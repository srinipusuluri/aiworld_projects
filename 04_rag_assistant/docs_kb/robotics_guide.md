# Line-Follower Robot Guide

## Parts
The kit contains a microcontroller board, two geared motors, a motor driver, three
infrared sensors, a battery holder for four AA cells and a laser-cut chassis.

## Wiring
Connect the left sensor to pin A0, the middle sensor to A1 and the right sensor to
A2. The motor driver uses pins 5 and 6 for speed.

## Programming idea
If the middle sensor sees the line, drive straight. If the left sensor sees it, slow
the left motor. If the right sensor sees it, slow the right motor.

## Troubleshooting
If the robot spins in circles, one motor is probably wired backwards: swap its two
wires. If it ignores the line, turn the small screw on the sensor until the light
changes over the black tape.

## Competition
The club robot race is held on the first Tuesday of May. The track is 6 metres long.
