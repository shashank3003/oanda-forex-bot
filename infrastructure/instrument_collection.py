import json
from models.instument import Instrument

class InstrumentCollection:
    _FILENAME = 'instruments.json'
    _API_KEYS = ['name', 'type', 'displayName', 'pipLocation', 
                  'displayPrecision', 'tradeUnitsPrecision', 'marginRate']
    
    def __init__(self):
        self.instruments_dict = {}

    def createFile(self, data, path):
        if data == None:
            print("Fail to create file. Data is None")
            return
        
        instruments_dict = {}

        for i in data:
            key = i['name']
            instruments_dict[key] = {
                k: i[k] for k in self._API_KEYS
            }

        fileLocation = f"{path}/{self._FILENAME}"
        with open(fileLocation, 'w') as f:
            f.write(json.dumps(instruments_dict, indent=2))


    def loadInstruments(self, path):
        self.instruments_dict = {}
        fileLocation = f"{path}/{self._FILENAME}"

        with open(fileLocation, 'r') as f:
            instruments = json.load(f)
            for k, v in instruments.items():
                self.instruments_dict[k] = Instrument.FromApiObj(v)

    def printInstruments(self):
        [print(k, v) for k, v in self.instruments_dict.items()]

instrumentCollection = InstrumentCollection()




