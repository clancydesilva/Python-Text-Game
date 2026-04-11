#123436262 - Clancy DeSilva
import os
import platform
def checkInt(userInput):
    '''
    Convert input from user into an integer but puts user in a while loop until they do enter a value that can be converted
    to an integer

    Args:
        Input from user

    Returns:
        Input from user as an integer
    
    Raises:
        N/A
    '''
    status = False
    while not status:
        try:
            userInput = int(userInput)
            status = True
        except:
            userInput = input("Enter a number: ")
    return userInput

def clearScreen():
    '''
    A function that clears terminal screen after every encounter, checks the platform program is running on

    Args:
        N/A
    
    Returns:
        N/A
    
    Raises:
        N/A
    '''
    if platform.system() == "Windows":
        os.system("cls")
    elif platform.system() == "Linux" or platform.system() == "Mac":
        os.system("cls")
    else:
        pass

skillIndex = {
        0:["Jab",0,10,None], 1:["Fireball",10,35,None], 2:["Thunder Shock",10,25,3], 3:["Tremor",15,30,2], 
        4:["Stone Edge",7,15,None], 5:["Zoltaark",30,50,None]
}

enemySkillIndex = {
        1:["Jab",0,15,None], 2:["Arrow",0,17,None], 3:["Poison Stab",10,20,None], 4:["Poison Bomb",30,30,None], 
        5:["Bone Rush",30,28,None]
}

#<skill no.>:[<name>,<mp cost>,<dmg>,<duration>]

# item_key: [name, type, effect_value]
# type: "potion_hp" | "potion_mp" | "junk"   effect_value: HP/MP restored (0 for junk)
itemIndex = {
    0: ["Health Potion", "potion_hp", 30],
    1: ["Mana Potion",   "potion_mp", 20],
    2: ["Dirty Rag",     "junk",       0],
    3: ["Animal Fang",   "junk",       0],
    4: ["Broken Bow",    "junk",       0],
    5: ["Bone",          "junk",       0],
    6: ["Elixir",        "potion_hp", 60],
}