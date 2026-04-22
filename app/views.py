from django.shortcuts import render, redirect
from .models import Flight, Airport
from django.contrib import messages
from datetime import datetime, date

def home(request):
    # Получаем все доступные рейсы
    all_flights = Flight.objects.filter(
        available_seats__gt=0,
        departure_time__date__gte=date.today()
    ).order_by('departure_time')[:10]
    
    # Считаем длительность
    for flight in all_flights:
        duration = flight.arrival_time - flight.departure_time
        hours = duration.seconds // 3600
        minutes = (duration.seconds % 3600) // 60
        flight.duration = f"{hours} ч {minutes} мин"
    
    airports = Airport.objects.all()
    
    context = {
        'today': date.today(),
        'airports': airports,
        'all_flights': all_flights
    }
    return render(request, 'app/home.html', context)

def search_flights(request):
    origin = request.GET.get('origin', '')
    destination = request.GET.get('destination', '')
    date_str = request.GET.get('date', '')
    
    flights = Flight.objects.filter(available_seats__gt=0)
    
    if origin:
        flights = flights.filter(origin__code=origin)
    if destination:
        flights = flights.filter(destination__code=destination)
    if date_str:
        search_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        flights = flights.filter(departure_time__date=search_date)
    else:
        flights = flights.filter(departure_time__date__gte=date.today())
    
    flights = flights.order_by('departure_time')
    
    for flight in flights:
        duration = flight.arrival_time - flight.departure_time
        hours = duration.seconds // 3600
        minutes = (duration.seconds % 3600) // 60
        flight.duration = f"{hours} ч {minutes} мин"
    
    return render(request, 'app/search_results.html', {'flights': flights})

def book_flight(request, flight_id):
    flight = Flight.objects.get(id=flight_id)
    
    if flight.available_seats > 0:
        flight.available_seats -= 1
        flight.save()
        messages.success(request, f'✅ Вы успешно забронировали билет на рейс {flight.flight_number} {flight.origin.city} → {flight.destination.city} за {flight.price} ₽')
    else:
        messages.error(request, '❌ К сожалению, билеты на этот рейс закончились')
    
    return redirect('home')