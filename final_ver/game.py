#123436262 - Clancy DeSilva
from hero import Hero
from map import Rest,Map
from index import clearScreen
import platform
import os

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

def playGame(map:Map, hero:Hero):
    '''
    Runs the game, providing a encounters for the Hero object (either Monster or Rest objects). Function ends when
    hero.hp becomes 0 or less or the entire dungeon is cleared (the for loop iterates over the whole list)

    Args:
        map -> Map object
        herp -> Hero object

    Returns:
        prints what is currently happening in the dungeon
    
    Raises:
        All errors already handled by the methods called
    '''
    print(f"You have entered a dungeon. Keep a look out for monsters and keep an eye on your HP and MP")
    proceed = input("Do you wish to proceed? (Y): ")
    proceed = "Y" #stall program to let user see dungeon layout
    if proceed == "Y":
        pass
    chamber = 0
    for mon in map:
        chamber+=1
        if type(mon) is Rest:
            clearScreen()
            print(f"Progress: {chamber}/{len(map)}")
            print("<----------------------------------You have encountered a Rest Chamber---------------------------------->")
            print("Healing Character!!")
            mon.heal(hero) #mon = rest
            proceed = input("Proceed to Next Chamber? (Y): ")
            proceed = "Y" #pause the clear screen for a few secs so user can see hp healed
            if proceed == "Y":
                pass
        else:
            clearScreen()
            print(f"Progress: {chamber}/{len(map)}")
            print(f"<----------------------------------You have encountered a {mon.getType()}---------------------------------->")
            while hero.hp > 0 and mon.hp > 0:
                hero.useSkill(mon)
                if mon.hp >= 0:
                    mon.useSkill(hero)
                if hero.hp <= 0:
                    print(f"Hero has died at the hand of a {mon.getType()}")
                    quit() 
            print(f"<----------------------------------{mon.getType()} has been Defeated!---------------------------------->")
            hero.levelUp()
            hero.recoverMana()
            hero.lootMonster(mon)
    print(f"Congratulations Hero {hero.name}!! You have conquered the dungeon.")

if __name__ == "__main__":
    myMap = Map()
    myMap.createMap()
    print("Current dungeon layout: ",end="")
    myMap.showMap()

    hero1 = Hero(100,100,[],{},"Clancy","Mage")
    hero1.name = "Klanxi"

    myMap = myMap.getMap()
    playGame(myMap, hero1)