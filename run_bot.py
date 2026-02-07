from bot.bot import Bot
from infrastructure.instrument_collection import instrumentCollection as ic

if __name__ == '__main__':
    # This line is required as the bot is using that pre-initialized instrumentCollection. Think of it as a singleton pattern.
    ic.loadInstruments('./data') 

    bot = Bot()
    bot.run()