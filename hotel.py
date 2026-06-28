import json
from datetime import datetime

class RoomNotAvailableError(Exception):
    pass

class InvalidDateError(Exception):
    pass

class Guest:
    def __init__(self, name, email):
        self.name = name
        self.email = email

    def to_dict(self):
        data = {"name":self.name, "email":self.email}
        return data

    @classmethod
    def from_dict(cls, data):
        guest = cls(data["name"], data["email"])
        return guest

class Room:
    def __init__(self, number, size, price, is_available=True):
        self.number = number
        self.size = size
        self.price = price
        self.is_available = is_available

    def to_dict(self):
        data = {"number":self.number, "size":self.size, "price":self.price, "is_available":self.is_available}
        return data

    @classmethod
    def from_dict(cls, data):
        room = cls(data["number"], data["size"], data["price"], data["is_available"])
        return room

class Booking:
    def __init__(self, guest, room, check_in, check_out):
        self.guest = guest
        self.room = room
        self.check_in = check_in
        self.check_out = check_out

    def to_dict(self):
        data = {"guest":self.guest.name, "room":self.room.number, "check_in":datetime.strftime(self.check_in, "%d-%m-%Y"), "check_out":datetime.strftime(self.check_out, "%d-%m-%Y")}
        return data

    @classmethod
    def from_dict(cls, guest_list, room_list, data):
        guest = next(guest for guest in guest_list if guest.name == data["guest"])
        room = next(room for room in room_list if room.number == data["room"])
        check_in = datetime.strptime(data["check_in"], "%d-%m-%Y")
        check_out = datetime.strptime(data["check_out"], "%d-%m-%Y")
        booking = cls(guest, room, check_in, check_out)
        return booking


class Hotel:
    def __init__(self):
        self.guest_list = []
        self.room_list = []
        self.bookings = []

    def register_guest(self, guest):
            self.guest_list.append(guest)

    def add_room(self, room_num):
            self.room_list.append(room_num)


    def show_available_rooms(self):
        for index, room in enumerate(self.room_list):
            if room.is_available:
                print(f"{index}. Room {room.number} - size: {room.size} - price: {room.price}$/night")

    def add_booking(self, booking):
            self.bookings.append(booking)

    def cancel_booking(self, booking):
        if booking in self.bookings:
            self.bookings.remove(booking)
        else:
            print("Booking was not found")

    def show_bookings(self):
        for index, booking in enumerate(self.bookings):
            print(f"{index}. {booking.guest.name}: {booking.room.number}: {datetime.strftime(booking.check_in, '%d-%m-%Y')} - {datetime.strftime(booking.check_out, '%d-%m-%Y')}")

    def to_dict(self):
        data = {"guests":[guest.to_dict() for guest in self.guest_list], "rooms":[room.to_dict() for room in self.room_list], "bookings":[booking.to_dict() for booking in self.bookings]}
        return data

    def save(self):
        with open("hotel.json", "w") as file:
            json.dump(self.to_dict(), file, indent=4)

    def load(self):
        try:
            with open("hotel.json", "r") as file:
                data = json.load(file)
        except FileNotFoundError:
            print("No save file available")
        else:
            self.guest_list = [Guest.from_dict(guest) for guest in data["guests"]]
            self.room_list = [Room.from_dict(room) for room in data["rooms"]]
            self.bookings = [Booking.from_dict(self.guest_list, self.room_list, booking) for booking in data["bookings"]]
    pass

def get_date(check_in, check_out):
    try:
        date1 = datetime.strptime(check_in, "%d-%m-%Y")
        date2 = datetime.strptime(check_out, "%d-%m-%Y")
    except ValueError:
        raise InvalidDateError("Wrong date format")
    else:
        if date1 >= date2:
            raise InvalidDateError("Impossible date")
        return date1, date2

def date_overlap(check_in, check_out, booking):
    return check_in < booking.check_out and check_out > booking.check_in

def hotel_menu(hotel):
    while True:
        print("1. Register")
        print("2. Show available rooms")
        print("3. Add booking")
        print("4. Cancel booking")
        print("5. Show bookings")
        print("6. Save & Quit")
        choice = input("Enter choice (1-6): ")
        match choice:
            case "1":
                while True:
                    name = input("Enter name: ")
                    if not name.isalpha():
                        print("Name cannot contain numbers or special characters")
                        continue
                    email = input("Enter email: ")
                    if "@" not in email or ".com" not in email:
                        print("email must contain '@' and '.com'.")
                        continue
                    hotel.register_guest(Guest(name, email))
                    print("Guest registered!")
                    break
            case "2":
                hotel.show_available_rooms()
            case "3":
                name = input("Enter name: ")
                email = input("Enter email: ")
                room_num = input("Enter room number: ")
                try:
                    room_num = int(room_num)
                except ValueError:
                    print("Invalid number")
                    continue
                if room_num not in [room.number for room in hotel.room_list]:
                    print("This room doesn't exist")
                    continue
                check_in = input("Enter check-in date (dd-mm-yyyy): ")
                check_out = input("Enter check-out date (dd-mm-yyyy): ")
                try:
                    date1, date2 = get_date(check_in, check_out)
                except InvalidDateError as e:
                    print(f"Error occurred: {e}")
                    continue
                guest = next((guest for guest in hotel.guest_list if guest.name == name and guest.email == email), None)
                if not guest:
                    print("Guest not found - register first!")
                    continue
                room = next((room for room in hotel.room_list if room.number == room_num), None)
                if not room:
                    print("Room not found!")
                    continue
                overlapping = any(date_overlap(date1, date2, booking) for booking in hotel.bookings if booking.room == room)
                try:
                    if overlapping:
                        raise RoomNotAvailableError("This room is already booked in this date")
                    else:
                        room.is_available = False
                        hotel.add_booking(Booking(guest, room, date1, date2))
                        print("Booking added!")
                except RoomNotAvailableError as e:
                    print(f"Error occurred: {e}")
            case "4":
                name = input("Enter name: ")
                email = input("Enter email: ")
                guest = next((guest for guest in hotel.guest_list if guest.name == name and guest.email == email), None)
                if not guest:
                    print("Guest not found")
                    continue
                else:
                    booking = next((booking for booking in hotel.bookings if booking.guest == guest), None)
                    if booking:
                        booking.room.is_available = True
                        hotel.cancel_booking(booking)
                        print("Booking cancelled!")
                    else:
                        print("Booking not found")
                        continue
            case "5":
                hotel.show_bookings()
            case "6":
                hotel.save()
                break

def main():
    hotel = Hotel()
    hotel.load()
    for booking in hotel.bookings:
        if booking.check_out < datetime.now():
            booking.room.is_available = True
    if not hotel.room_list:
        hotel.add_room(Room(100, 1, 200))
        hotel.add_room(Room(101, 1, 220))
        hotel.add_room(Room(102, 2, 300))
        hotel.add_room(Room(103, 2, 330))
        hotel.add_room(Room(104, 3, 500))
        hotel.add_room(Room(105, 3, 520))
        hotel.add_room(Room(106, 4, 700))
        hotel.add_room(Room(107, 4, 740))
    hotel_menu(hotel)

if __name__ == "__main__":
    main()
