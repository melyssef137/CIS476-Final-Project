#Moe
from models import CarListing


class CarBuilder:

    def __init__(self):
        self.car = CarListing()

    #set the owner 
    
    def set_owner(self, owner_id):
        self.car.owner_id = owner_id
        return self

    #set the vehicle information
    
    def set_details(self, make, model, year, mileage):
        self.car.make = make
        self.car.model = model
        self.car.year = year
        self.car.mileage = mileage
        return self

    #set the pickup location
    
    def set_location(self, location):
        self.car.location = location
        return self

    #set the daily rental price
    
    def set_price(self, price):
        self.car.price_per_day = price
        return self

    #set the dates when the car is available
    
    def set_availability(self, start_date, end_date):
        self.car.available_from = start_date
        self.car.available_until = end_date
        return self

    #set information about the car
    
    def set_description(self, description):
        self.car.description = description
        return self

    def set_transmission(self, transmission):
        self.car.transmission = transmission
        return self

    #return completed car listing
    
    def build(self):
        car = self.car
        self.car = CarListing()
        return car