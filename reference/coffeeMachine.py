# Full archive at Day12 folder of https://github.com/Sana-Allah-Kheiri/100-Days-of-code
import sys
import time
import random
import csv
import math as mth
retry = 1

def exitF(): # To exit the app
    print("Developed by...");
    print("Sana");
    time.sleep(1)
    print("ALLAH");
    time.sleep(1)
    print("Kheiri");
    sys.exit("Follow me on Github: github.com/Sana-Allah-Kheiri ")

def retryF(): # To improve user experience
    retry = input(" Type 0 to quit | Type 1 to enjoy another coffee :D ");
    retry = int(retry);
    if (retry == 0):
        exitF();
    else:
        retry = 1;

def checkResources (resources, UserOrder):
    #UserOrder: 1 for Espresso, 2 for Latte & 3 for Cappuccino
    # resources is a dictionary holding value of remaining milk, water & coffee
    result = True; #True means we have enough resources, False means we dont
    if (UserOrder == 1):
        if(resources['water'] < 50 or resources['coffee'] < 18):
            result = False;
    if (UserOrder == 2):
        if(resources['water'] < 200 or resources['coffee'] < 24 or resources['milk'] < 150):
            result = False;
    if (UserOrder == 3):
        if(resources['water'] < 250 or resources['coffee'] < 24 or resources['milk'] < 100):
            result = False;

    return result


def checkTransaction (totalInput, price):
    result = 0 #0: fit , -1: under , 1:over
    #InChange = 0.0
    if(totalInput > price):
        result = 1
        #InChange = totalInput - price
        #print (f'Here is your change {InChange:.2f} $')
    if (totalInput == price):
        result = 0
        #print('Processing your coffee')
    if (totalInput < price):
        result = -1
        #diff = price - totalInput
        #print(f'Not enough cash, you are {diff:.2f} $ low')
    return(result)

def finalVendyMessage (transactionStatus):

    if(transactionStatus==0):
        print("Enjoy your coffee :)")
    if(transactionStatus==1):
        changeAmount = totalInput - price
        print(f"Get your {changeAmount} in change...")
        print("Enjoy your coffee :)")
    if(transactionStatus== -1 ):
        print("Sorry not enough cash, all refunded :(")

def updateAndReportResources(resources, userOrder):
    if(userOrder == 1): # user chooses Espresso
        resources['money'] += 1.5
        resources['water'] -= 50
        resources['coffee'] -= 18
    if (userOrder == 2): #Lattee
        resources['money'] += 2.5
        resources['water'] -= 200
        resources['coffee'] -= 24
        resources['milk'] -= 150
    if (userOrder == 3): #Cappucino
        resources['money'] += 3.0
        resources['water'] -= 250
        resources['coffee'] -= 24
        resources['milk'] -= 100
    return resources


def startMenu ():

    print(""" 
    What can I do for you?
    1. Report me how many cup of each coffee can you make
    2. Make a coffee
    """)


def CoffeeMenu ():

    print(""" 
    Choose you favorite flavors and quantity of each:
    1. Espresso (1.5 $)
    2. Latte (2.5 $)
    3. Cappuccino (3 $)

    """)

# Start Coffee Machine
while(retry == 1):

    print("""
       __________________________
      |                          |
      | Paratopic Coffee Machine |
      |__________________________|
      |                          |
      |    .------------.        |
      |    |  COFFEE    |        |
      |    |  MACHINE   |        |
      |    '------------'        |
      |                          |
      |      .--------.          |
      |      |        |          |
      |      |  /\    |          |
      |      | /  \\   |         |
      |      | \__/   |          |
      |      '--------'          |
      |                          |
      |   [1] Espresso           |
      |   [2] Latte              |
      |   [3] Cappuccino         |
      |                          |
      |       [ INSERT COIN ]    |
      |__________________________|
      |                          |
      |       .--------.         |
      |       | COFFEE |         |
      |       |  CUP   |         |
      |       '--------'         |
      |__________________________|
             |          |
             |__________|

          FRESH COFFEE 24/7 :D
""")

    
    #Requirements dictionary : price in USD , Water/Milk voume in ml, Coffee weight in gram
    Espresso = {'price' : 1.5 , 'water' : 50 , 'coffee': 18 , 'milk' : 0 } 
    Latte = {'price' : 2.5 , 'water' : 200 , 'coffee': 24 , 'milk' : 150 }
    Cappuccino = {'price' : 3 , 'water' : 250 , 'coffee': 24 , 'milk' : 100 } 
    
    #Water and milk are in MiliLiter(ml) , Coffee in gram , money in USD
    resources = {'water': 300 , 'milk' : 200 , 'coffee' : 100 , 'money' : 0.0 }

    startMenu ()

    userChoice = int(input("Enter 1 or 2: "))
    if (userChoice == 1):
        print("According to available resources:")
        print("Coffee:" , resources['coffee'] , "gram(s)" )
        print("Water:" , resources['water'] , "ml" )
        print("Milk:" , resources['milk'] , "ml" )
        #totalNuOfProducableCappuccino = min ( mth.floor(resources['water'] / Cappuccino['water']) , mth.floor(resources['milk'] / Cappuccino['milk']) , mth.floor(resources['coffee'] / Cappuccino['coffee']))
        #totalNuOfProducableLatte = min ( mth.floor(resources['water'] / Latte['water']) , mth.floor(resources['milk'] / Latte['milk']) , mth.floor(resources['coffee'] / Latte['coffee']))
        #totalNuOfProducableEspresso = min ( mth.floor(resources['water'] / Espresso['water']) , mth.floor(resources['milk'] / Espresso['milk']) , mth.floor(resources['coffee'] / Espresso['coffee']))       
        #print(f"I can make {totalNuOfProducableEspresso} cup(s) of Espresso, {totalNuOfProducableLatte} cup(s) of Latte , {totalNuOfProducableCappuccino} cup(s) of Cappuccino ")
    if (userChoice == 2):
        CoffeeMenu () #Print coffee flavors menu list
        userOrder = int(input('Enter order index: '))
        if(checkResources (resources, userOrder)):
            if(userOrder == 1): # Choosing Espresso
                price = 1.5
                print("Please insert 1$ and two quarters...")
                dollar_amount = int(input('Enter Dollar number:'))
                quarter_amount = int(input('Enter quarters number'))
                totalInput = dollar_amount + (0.25)*(quarter_amount)
                transactionStatus = checkTransaction(totalInput, price)
                finalVendyMessage (transactionStatus)
                if (totalInput == price):
                    r = updateAndReportResources(resources, userOrder)
                    print("Remaining resources:" , r)

            if(userOrder == 2): # Choosing Latte
                price = 2.5
                print("Please insert 2$ and two quarters...")
                dollar_amount = int(input('Enter Dollar number:'))
                quarter_amount = int(input('Enter quarters number'))
                totalInput = dollar_amount + (0.25)*(quarter_amount)
                transactionStatus = checkTransaction(totalInput, price)
                finalVendyMessage (transactionStatus)
                if (totalInput == price):
                    r = updateAndReportResources(resources, userOrder)
                    print("Remaining resources:" , r)

            if (userOrder == 3): # Choosing Cappucino
                price = 3
                print("Please insert 3 $ cash... ")
                dollar_amount = int(input('Enter Dollar number:'))
                quarter_amount = int(input('Enter quarters number'))
                totalInput = dollar_amount + (0.25)*(quarter_amount)
                transactionStatus = checkTransaction(totalInput, price)
                finalVendyMessage (transactionStatus)
                if (totalInput == price):
                    r = updateAndReportResources(resources, userOrder)
                    print("Remaining resources:" , r)
        else:
            print("Sorry I have run out of resources, call support team: +1-914-523-4785 ")



        
                
                

   
    retryF();
