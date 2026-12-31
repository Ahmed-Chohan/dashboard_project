# Hotel Booking Demand Dashboard

## Install
    pip install -r requirements.txt

## Run
    streamlit run app.py

## Dataset
- File: data/hotel_bookings.csv
- Link: https://www.kaggle.com/datasets/jessemostipak/hotel-booking-demand
- License: Attribution 4.0 International (CC BY 4.0), https://creativecommons.org/licenses/by/4.0/
- Original source: Antonio, Almeida and Nunes, "Hotel booking demand datasets", Data in Brief, 2019

## Cleaning
- Removed exact duplicate rows (there is no booking ID, so some may be separate bookings)
- Dropped `company` (mostly empty); treated `agent` as a category
- Built `arrival_date` from year, month and day
- Filled missing numbers with the median and missing text with "Unknown"
- Removed negative or extreme prices and bookings with no guests

## Main insights
1. City Hotel usually charges more per night than Resort Hotel (higher median ADR), and Online TA and Direct bookings have the highest average ADR.
2. Prices are highest in summer, peaking in August, and much lower from November to January.
3. About 27.5% of bookings are cancelled, and bookings made further in advance are somewhat more likely to be cancelled (a weak correlation of 0.2).
