import logging
import sys
from binance import Client
from binance.exceptions import BinanceAPIException, BinanceOrderException

# Setup logging
logging.basicConfig(filename='trading_bot.log',
                    level=logging.INFO,
                    format='%(asctime)s - %(levelname)s - %(message)s')

class BasicBot:
    def __init__(self, api_key, api_secret, testnet=True):
        self.client = Client(api_key, api_secret)
        if testnet:
            self.client.API_URL = 'https://testnet.binancefuture.com/fapi/v1'
        logging.info("Initialized Binance Futures Testnet Client")

    def place_order(self, symbol, side, order_type, quantity, price=None, stop_price=None):
        try:
            logging.info(f"Placing order - Symbol: {symbol}, Side: {side}, Type: {order_type}, Qty: {quantity}, Price: {price}, Stop Price: {stop_price}")

            if order_type == 'MARKET':
                order = self.client.futures_create_order(
                    symbol=symbol,
                    side=side,
                    type=order_type,
                    quantity=quantity
                )
            elif order_type == 'LIMIT':
                order = self.client.futures_create_order(
                    symbol=symbol,
                    side=side,
                    type=order_type,
                    timeInForce='GTC',
                    quantity=quantity,
                    price=price
                )
            elif order_type == 'STOP_LIMIT':
                if stop_price is None:
                    logging.error("Stop price must be provided for STOP_LIMIT order")
                    print("Error: Stop price required for STOP_LIMIT order.")
                    return None
                order = self.client.futures_create_order(
                    symbol=symbol,
                    side=side,
                    type='STOP_LOSS_LIMIT',
                    timeInForce='GTC',
                    quantity=quantity,
                    price=price,
                    stopPrice=stop_price
                )
            else:
                logging.error(f"Unsupported order type: {order_type}")
                print(f"Unsupported order type: {order_type}")
                return None

            logging.info(f"Order response: {order}")
            return order
        except BinanceAPIException as e:
            logging.error(f"Binance API Exception: {e}")
            print(f"API error: {e}")
        except BinanceOrderException as e:
            logging.error(f"Binance Order Exception: {e}")
            print(f"Order error: {e}")
        except Exception as e:
            logging.error(f"Unexpected error: {e}")
            print(f"Error: {e}")
        return None

def get_order_details(order_type):
    symbol = input("Symbol (e.g. BTCUSDT): ").upper()
    side = input("Side (BUY or SELL): ").upper()
    quantity = input("Quantity (contracts): ")

    price = None
    stop_price = None

    if order_type == "LIMIT":
        price = input("Limit Price: ")
    elif order_type == "STOP_LIMIT":
        stop_price = input("Stop Price: ")
        price = input("Limit Price: ")

    # Validate inputs
    if side not in ['BUY', 'SELL']:
        print("Invalid side. Must be BUY or SELL.")
        return None
    try:
        quantity = float(quantity)
        if quantity <= 0:
            raise ValueError
        if price is not None:
            price = float(price)
            if price <= 0:
                raise ValueError
        if stop_price is not None:
            stop_price = float(stop_price)
            if stop_price <= 0:
                raise ValueError
    except ValueError:
        print("Quantity, price, stop price must be positive numbers.")
        return None

    return symbol, side, order_type, quantity, price, stop_price

def main_menu():
    print("\n--- Binance Futures Trading Bot ---")
    print("1: Place Market Order")
    print("2: Place Limit Order")
    print("3: Place Stop-Limit Order")
    print("4: View Log File")
    print("5: Exit")

def show_log_file():
    try:
        with open('trading_bot.log', 'r') as f:
            content = f.read()
            print("\n--- Log File Contents ---")
            print(content if content else "Log is empty.")
    except FileNotFoundError:
        print("Log file not found.")

def main():
    API_KEY = 'your_api_key_here'
    API_SECRET = 'your_api_secret_here'
    bot = BasicBot(API_KEY, API_SECRET)

    while True:
        main_menu()
        choice = input("Choose an option (1-5): ")

        if choice == '1':
            details = get_order_details("MARKET")
        elif choice == '2':
            details = get_order_details("LIMIT")
        elif choice == '3':
            details = get_order_details("STOP_LIMIT")
        elif choice == '4':
            show_log_file()
            continue
        elif choice == '5':
            print("Exiting program. Goodbye!")
            break
        else:
            print("Invalid option. Choose 1-5.")
            continue

        if details:
            symbol, side, order_type, quantity, price, stop_price = details
            order_response = bot.place_order(symbol, side, order_type, quantity, price, stop_price)
            if order_response:
                print("Order placed successfully:")
                print(order_response)
            else:
                print("Failed to place order. Check logs.")

if __name__ == "__main__":
    main()
