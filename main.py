import telebot
import requests
import json
from telebot import types

bot = telebot.TeleBot('8731323217:AAHBaqFKnT7iKcz06qq_CU2ukPKfHWICGns')
API = '015b321bf806d45a9fd228bc708a27ee'

user_weather_data = {}

def buttons_city_result(message):
    markup = types.InlineKeyboardMarkup()
    btn_temperature = types.InlineKeyboardButton('Температура', callback_data='temp')
    btn_w_description = types.InlineKeyboardButton('Описание', callback_data='desc')
    btn_wind_speed = types.InlineKeyboardButton('Скорость ветра', callback_data='wind')
    markup.add(btn_temperature)
    markup.add(btn_w_description, btn_wind_speed)
    return markup


@bot.message_handler(commands=['start'])
def start(message):
    bot.send_message(message.chat.id,'Привет! Это бот для просмотра погоды. Введите город:')

@bot.message_handler(content_types=['text'])
def get_text(message):
    city = message.text.strip().lower()

    try:
        res = requests.get(f'https://api.openweathermap.org/data/2.5/weather?q={city}&appid={API}&units=metric',
                           timeout=10)
        res.raise_for_status()  # ИЗМЕНЕНО: Проверка на HTTP ошибки
        data = json.loads(res.text)

    except requests.exceptions.Timeout:
        bot.send_message(message.chat.id, 'Превышено время ожидания ответа от сервера погоды. Попробуйте позже.')
        return

    except requests.exceptions.ConnectionError:
        bot.send_message(message.chat.id, 'Ошибка подключения к интернету. Проверьте соединение.')
        return

    except requests.exceptions.HTTPError as e:
        if res.status_code == 404:
            bot.send_message(message.chat.id, 'Город не найден. Попробуйте еще раз.')
        else:
            bot.send_message(message.chat.id, f'Ошибка при получении данных: {e}')
        return

    except json.JSONDecodeError:
        bot.send_message(message.chat.id, 'Ошибка при обработке данных от сервера.')
        return

    except Exception as e:
        bot.send_message(message.chat.id, f'Произошла неизвестная ошибка: {e}')
        return

    if res.status_code == 200:
        temp = data['main']['temp']
        w_description = data['weather'][0]['main']
        wind_speed = data['wind']['speed']

        # Сохраняем данные о погоде
        user_weather_data[message.chat.id] = {
            'temp': temp,
            'desc': w_description,
            'wind': wind_speed,
            'city': city.capitalize()
        }
        bot.send_message(message.chat.id,
            f'Вы выбрали город {city.capitalize()}, что хотите узнать?',
            reply_markup=buttons_city_result(message)
        )

    else:
        bot.send_message(message.chat.id, 'Город не найден. Попробуйте еще раз.')

@bot.callback_query_handler(func=lambda call: True)
def callback_handler(call):
    weather_data = user_weather_data.get(call.message.chat.id) # Получаем данные о погоде
    if weather_data:
        if call.data == 'temp':
            bot.send_message(call.message.chat.id, f'Температура в городе — {weather_data["temp"]}°C')
        elif call.data == 'desc':
            bot.send_message(call.message.chat.id, f'Погода в городе — {weather_data["desc"]}')
        elif call.data == 'wind':
            bot.send_message(call.message.chat.id, f'Скорость ветра в городе — {weather_data["wind"]} м/с')
    else:
        bot.send_message(call.message.chat.id, 'Сначала введите название города, чтобы узнать погоду!')

bot.polling(none_stop=True)