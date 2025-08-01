from flask import Flask 
from binance.client import Client 
from config import api_key , api_secret, qnty_arr, SL, TP,leverage
from flask import request
from datetime import datetime
import json
import requests
import os
import requests
import math
api_key_ = api_key
api_secret_ = api_secret
produc  = True;print(os.environ.get("D",None));print("keys")
GLOBAL_CLIENT = {}
api_data = []
if(produc):
    api_data = json.loads(os.environ.get("D",None))


for e in api_data:
    for each in api_data[e]: 
        client = Client(each[1], each[2])
        client.API_URL = 'https://testnet.binancefuture.com/fapi'
        GLOBAL_CLIENT[each[0]] = client


#client = Client(api_key_, api_secret_)

app = Flask(__name__)

TELEGRAM_TOKEN="5657253759:AAHgpSW2JdmgBVtioj_IIek9gixzjvdMAPw"
CHANNEL_ID="-1001827539444"
def send_message(message):
    url = "https://api.telegram.org/bot{}/sendMessage?chat_id={}&text={}&parse_mode=markdown".format(TELEGRAM_TOKEN, CHANNEL_ID, message) 
    res = requests.get(url)

send_message('copytrade api connected successfully')

def get_asset_balance_(client,asset,is_totl=False):
    for each in client.futures_account_balance():
        if(each['asset'] ==asset ):
            if(is_totl):
                return each
            return float(each['maxWithdrawAmount'])



def get_tick_and_step_size(symbol,client):
    tick_size = None
    step_size = None
    #symbol_info = client.get_symbol_info(symbol)
    info = client.futures_exchange_info();#print(info)
    for each in info['symbols']:
        if(each['symbol'] != symbol):
            continue
        symbol_info = each
        for filt in symbol_info['filters']:
            if filt['filterType'] == 'PRICE_FILTER':
                tick_size = float(filt['tickSize'])
            elif filt['filterType'] == 'LOT_SIZE':
                step_size = filt['stepSize'];#print(filt['stepSize'])
        return str(step_size).rstrip("0")



def get_quan(symbol):
    url  = "https://api.binance.com/api/v3/ticker/price?symbol="+ symbol
    res = requests.get(url)
    value = float(res.json()['price'])
    return value


def create_order(symbol,side,quantity,reduceOnly,client,id_='',group=""):
    if(reduceOnly):
        print("got reduce only order");side_ = "BUY" if side == "SELL" else "SELL";typ = "CLOSE"
        order = client.futures_create_order(
            symbol=symbol, side=side_,positionSide="LONG" if side == "BUY" else "SHORT", type="MARKET", quantity=quantity)
    else:
        order = client.futures_create_order(
            symbol=symbol, side=side, type="MARKET",positionSide="LONG" if side == "BUY" else "SHORT", quantity=quantity);typ="OPEN"
    usd_ = float(client.get_symbol_ticker(symbol=symbol)['price'])  * quantity
    print(datetime.now().isoformat(),order);send_message(group+" Copy "+side+"("+typ+")"+" ORDER "+str(id_)+" of "+str(symbol)+" Qty "+str(quantity)+" usdt "+str(usd_))

"""
[{\"MODE\":\"HEDGE\",\"TT\":\"BUY\",\"TS\":\""+syminfo.ticker+"\",\"Q\":\"
"+str.tostring(qty_size)+"\",\"OT\":\"MARKET\",\"AT\":\"BI
NANCE_PERPETUAL\"}]

[{\"MODE\":\"HEDGE\",\"TT\":\"SELL\",\"TS\":\""+
syminfo.ticker+"\",\"Q\":\""+str.tostring(qty_size)+"\",\"OT
\":\"MARKET\",\"AT\":\"BINANCE_PERPETUAL\"}]

[{\"MODE\":\"HEDGE\",\"TT\":\"BUY\",\"CLOSE\":\"CLOSE\",\"TS\":\""+syminfo.ticker+"\",
\"Q\":\""+str.tostring(qty_size1)+"\",\"AT\":\"BINANCE_PERPETUAL\"}]"


"""
def create_order_(id_,value,group=""):
    # data = request.data
    # id_ = request.args.get('id')
    if(not id_):
        return "{'ok':'false'}"
        return;
    found = False;
    dt = None;
    client = None;


    if(GLOBAL_CLIENT.get(id_)):
        found = True;
        dt = GLOBAL_CLIENT[id_];
        client = dt;
    if(not found):
        return "{'ok':'false'}"
        return 

    # print(request,request.data)
    # AMOUNT = float(each[3])
    # api_key_ = dt[1]
    # api_secret_ = dt[2]
    # value = request.data.decode("latin-1")
    json_ = json.loads(value)
    # print(json_)
    order_reduceOnly = False
    order_symbol = json_[0]['TS']
    order_side = json_[0]['TT']
    order_quantity = float(json_[0]['Q'])
    # QUAN = float(AMOUNT / get_quan(symbol) );
    # QUAN = round_down(QUAN,len(get_tick_and_step_size(symbol,client).split(".")[1]));
    try:
        x = json_[0]['CLOSE']
        order_reduceOnly = True
    except:
        pass
    # for i in range(len(api_key_)):
    # QUAN = round_down(QUAN,len(get_tick_and_step_size(symbol,client).split(".")[1]));
    qnty=order_quantity
    create_order(order_symbol,order_side,qnty,order_reduceOnly,client,id_,group)
    return "{'ok':'true'}"

@app.route("/create_order",methods=["POST"])
def func():
    data = request.data
    id_ = request.args.get('id')
    if(not id_):
        return "{'ok':'false'}"
        return;
    
    client = None;found = False;
    if(GLOBAL_CLIENT.get(id_)):
        found = True;
        dt = GLOBAL_CLIENT[id_];
        client = dt;

    if(not found):
        return "{'ok':'false'}"
        return 

    # print(request,request.data)
    # AMOUNT = float(each[3])
    
    value = request.data.decode("latin-1")
    json_ = json.loads(value)
    # print(json_)
    order_reduceOnly = False
    order_symbol = json_[0]['TS']
    order_side = json_[0]['TT']
    order_quantity = float(json_[0]['Q'])
    # QUAN = float(AMOUNT / get_quan(symbol) );
    # QUAN = round_down(QUAN,len(get_tick_and_step_size(symbol,client).split(".")[1]));
    try:
    	x = json_[0]['CLOSE']
    	order_reduceOnly = True
    except:
    	pass
    # for i in range(len(api_key_)):
    # QUAN = round_down(QUAN,len(get_tick_and_step_size(symbol,client).split(".")[1]));
    qnty=order_quantity
    create_order(order_symbol,order_side,qnty,order_reduceOnly,client,id_)
    return "{'ok':'true'}"
 
	
	
@app.route("/get_balance",methods=["GET","POST"])
def send_balance_():
    already_processed = []
    final_string = "BALANCE\n\n"
    for e in api_data:
        for each in api_data[e]: 
            # if(id_  == each[0]):
                # found = True
            if(each[0] in already_processed):
                continue
            client = None;dt = None
            if(GLOBAL_CLIENT.get(each[0])):
                found = True;
                dt = each;
                client = GLOBAL_CLIENT.get(each[0]);
            usdt_ = get_asset_balance_(client,"USDT",True)
            busd_ = get_asset_balance_(client,"BUSD",True)
            final_string+=dt[0]+"\n"
            final_string+="USDT(Total): "+str(usdt_['balance'])+"\n"
            final_string+="USDT(available): "+str(usdt_['maxWithdrawAmount'])+"\n"

            final_string+="BUSD(Total): "+str(busd_['balance'])+"\n"
            final_string+="BUSD(available): "+str(busd_['maxWithdrawAmount'])+"\n"

            final_string+="\n"
            already_processed.append(dt[0])
    send_message(final_string)
    return str(final_string)


@app.route("/1000_order",methods=["POST"])
def func_1000():
    data = request.data;
    for each in api_data['1000']:
        try:
            create_order_(each[0],data,'(1000)');print(each[0]," creating order")#requests.post(base_url+each[0],data=data)
        except Exception as e:
            send_message("1000- "+each[0]+": "+str(e));print(e)
    return "{'ok':'true'}"

@app.route("/2500_order",methods=["POST"])
def func_2500():
    data = request.data;
    for each in api_data['2500']:
        try:
            create_order_(each[0],data,'(2500)');print(each[0]," creating order")#requests.post(base_url+each[0],data=data)
        except Exception as e:
            send_message("2500- "+each[0]+": "+str(e));print(e)
    return "{'ok':'true'}"

@app.route("/5000_order",methods=["POST"])
def func_5000():
    data = request.data;
    for each in api_data['5000']:
        try:
            create_order_(each[0],data,"(5000)");print(each[0]," creating order")#requests.post(base_url+each[0],data=data)
        except Exception as e:
            send_message("5000- "+each[0]+": "+str(e));print(e)
    return "{'ok':'true'}"

@app.route("/10000_order",methods=["POST"])
def func_10000():
    data = request.data;
    for each in api_data['10000']:
        try:
            create_order_(each[0],data);print(each[0]," creating order")#requests.post(base_url+each[0],data=data)
        except Exception as e:
            send_message(each[0]+": "+str(e));print(e)
    return "{'ok':'true'}"

@app.route("/30000_order",methods=["POST"])
def func_30000():
    data = request.data;
    for each in api_data['30000']:
        try:
            create_order_(each[0],data,"(30000)");print(each[0]," creating order")#requests.post(base_url+each[0],data=data)
        except Exception as e:
            send_message(each[0]+": "+str(e));print(e)
    return "{'ok':'true'}"


@app.route("/50000_order",methods=["POST"])
def func_50000():
    data = request.data;
    for each in api_data['50000']:
        try:
            create_order_(each[0],data,"(50000)");print(each[0]," creating order")#requests.post(base_url+each[0],data=data)
        except Exception as e:
            send_message(each[0]+": "+str(e));print(e)
    return "{'ok':'true'}"


@app.route("/80000_order",methods=["POST"])
def func_80000():
    data = request.data;
    for each in api_data['80000']:
        try:
            create_order_(each[0],data);print(each[0]," creating order")#requests.post(base_url+each[0],data=data)
        except Exception as e:
            send_message(each[0]+": "+str(e));print(e)
    return "{'ok':'true'}"

@app.route("/100000_order",methods=["POST"])
def func_100000():
    data = request.data;
    for each in api_data['100000']:
        try:
            create_order_(each[0],data);print(each[0]," creating order")#requests.post(base_url+each[0],data=data)
        except Exception as e:
            send_message(each[0]+": "+str(e));print(e)
    return "{'ok':'true'}"



if __name__ == "__main__":
	
    #price = client.futures_exchange_info()
    
    #print(price)
    #reate_order("buy")
    app.run()
    #order = client.futures_create_order(
	 #symbol=SYMBOL, side="BUY", type="MARKET", quantity=quantity, isolated=True)



