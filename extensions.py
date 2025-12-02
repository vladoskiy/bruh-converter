import requests
import telebot
import json


TOKEN = "8323699905:AAF6Cm13bcdrLp6hiWBsAq4IKDmv85kkMbo"


bot = telebot.TeleBot(TOKEN)

keys = {
    "Евро": "EUR",
    "Доллар": "USD",
    "Рубль": "RUB",
    "Юань": "CNY",
}
#Словарь для всех регистров
normalized_keys = {k.lower(): v for k, v in keys.items()}
#Исключения
class ConvertionException(Exception):
    pass

class CryptoConverter:
    @staticmethod
    def convert(quote: str, base: str, amount: str):
        quote_key = quote.strip().lower()
        base_key = base.strip().lower()


        # Получаем тикеры валют

        try:
            quote_ticker = normalized_keys[quote_key]
            base_ticker = normalized_keys[base_key]
        except KeyError as e:
            raise ConvertionException(f'Короче не вышло обработать данную валюту {e.args[0]}')

            # Проверка на одинаковые валюты

        if quote_ticker == base_ticker:
            raise ConvertionException(f'С головой всё в порядке? На одну и ту же валюту {base} да зачем конверировать. ')

        try:
            amount = float(amount)
        except ValueError:
            raise ConvertionException(f'Да по-братски сказал же что код сырой. Не получилось обработать количество {amount}.')

        r = requests.get(f"https://min-api.cryptocompare.com/data/price?fsym={quote_ticker}&tsyms={base_ticker}")

        # Запрашиваем курс

        if r.status_code != 200:
            raise ConvertionException("Суета на сервисе, попробуй позже.")

        try:
            data = r.json()
        except ValueError:
            raise ConvertionException("Ошибка получения тигринных данных от API.")

        if base_ticker not in data:
            raise ConvertionException('API не вернул нужный курс. Не суети да, вернёт он нормальный, просто время надо')

        rate = data[base_ticker]
        total_base = amount * rate

        return total_base


@bot.message_handler(commands=["start", "help"])
def help(message: telebot.types.Message):
    text = (
               "Чтобы начать работу введите команду боту в следующем формате: \n"
    "<имя валюты, лее (с утра мне голову не делай, пиши давай> <в какую валюту перевести, да, давай быстрее сказал уже> <количество переводимой валюты, меньше ляма принимать не буду, ладно шучу я так, не сердись, только 0 не вводи>\n\n"
    "Чтобы брат все валюты ты с кайфом посмотрел, вот команда: /values \n"
    "Пример: Доллар Рубль 100\n"
    )
    bot.reply_to(message, text)

@bot.message_handler(commands=["values"])
def values(message: telebot.types.Message):
    text = "Все валюты, брат (только 4):\n" + "\n".join(keys.keys())
    bot.reply_to(message, text)

@bot.message_handler(content_types=['text', ])
def convert(message: telebot.types.Message):

    values = message.text.split(' ')
    try:
        if len(values) != 3:
            raise ConvertionException("Неверное количество параметров. Введите 3 значения, чтобы по кайфу было.")
        quote, base, amount = values
        total_base = CryptoConverter.convert(quote, base, amount)
    except ConvertionException as e:
        bot.reply_to(message, f"Ошибка пользователя\n{e}")
    except Exception as e:
        bot.reply_to(message, f"Не удалось обработать команду\n{e}")
    else:
        text = f"Тигринная конвертируемая цена,специально для тебя, братишка {amount} {quote} в {base} - {total_base}"
        bot.send_message(message.chat.id, text)

bot.polling(none_stop=True)