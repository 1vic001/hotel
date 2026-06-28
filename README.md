# Hotel Booking System

A command-line hotel booking system built with Python.

## Features
- Register guests with name and email validation
- View available rooms filtered by availability
- Book rooms with date conflict detection
- Cancel existing bookings
- Automatic room release when booking expires
- Data persists between sessions using JSON file storage

## Concepts used
- Object Oriented Programming (4 classes: Hotel, Room, Guest, Booking)
- Custom exceptions (InvalidDateError, RoomNotAvailableError)
- File I/O with JSON serialization
- Date range overlap detection using datetime
- Class methods for object reconstruction from saved data

## How to run
python hotel_booking.py

## Room types
| Size | Type    | Price/night |
|------|---------|-------------|
| 1    | Single  | $200-220    |
| 2    | Double  | $300-330    |
| 3    | Suite   | $500-520    |
| 4    | Deluxe  | $700-740    |

## Date format
All dates should be entered in DD-MM-YYYY format
