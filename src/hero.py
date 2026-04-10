#123436262 - Clancy DeSilva
import random
from src.index import skillIndex, checkInt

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

class Hero(object):
    def __init__(self, hp:int, mp:int, skills:list, inventory:dict, name:str, hero_type:str):
        if type(name) is not str:
            raise TypeError("<name> must be a string")
        else:
            self._name = name
        if type(hero_type) is not str:
            raise TypeError("<hero_type> must be a string")
        else:
            self._hero_type = hero_type
        if type(inventory) is not dict:
            raise TypeError("<inventory> must be an empty dictionary")
        else:
            self._inventory = inventory
        if type(hp) is not int and type(mp) is not int:
            raise TypeError("<hp> and <mp> must be integers")
        else:
            self._hp = hp
            self._maxHp = hp
            self._mp = mp
            self._maxMp = mp
        if type(skills) is not list:
            raise TypeError("<skills> must be an empty list")
        else:
            self._skills = skills #list
            self._skills.append(0)
            self._skills.append(1)

    def getHp(self):
        return self._hp
    
    def setHp(self,newHp):
        if type(newHp) is not int:
            raise TypeError("HP must be an integer")   
        self._hp = newHp

    def getMp(self):
        return self._mp
    
    def setMp(self,newMp):
        if type(newMp) is not int:
            raise TypeError("MP must be an integer")
        self._mp = newMp

    def getMaxHp(self):
        return self._maxHp
    
    def setMaxHp(self,newMaxHp):
        if type(newMaxHp) is not int:
            raise TypeError("Max MP must be an integer")        
        self._maxHp = newMaxHp

    def getMaxMp(self):
        return self._maxMp
    
    def setMaxMp(self,newMaxMp):
        if type(newMaxMp) is not int:
            raise TypeError("Max MP must be an integer")
        self._maxMp = newMaxMp

    def getName(self):
        return self._name

    def setName(self,newName):
        if type(newName) is not str:
            raise TypeError("Name must be a string")
        self._name = newName
    
    hp = property(getHp, setHp)
    mp = property(getMp, setMp)
    maxHp = property(getMaxHp, setMaxHp)
    maxMp = property(getMaxMp, setMaxMp)
    name = property(getName, setName)

    def getSkills(self):
        return self._skills

    def getSkillNames(self):
        '''
        Get the name of the dictionary in another file self._skills contains the keys

        Args:
            N/A

        Returns:
            List of strings (values of a dict)

        Raises:
            N/A
        '''
        skills = []
        for n in self.getSkills():
            skills.append(skillIndex[n][0])
        return skills
    
    def updateSkills(self, skillNo):
        self._skills.append(skillNo)
        
    def getInventory(self):
        return self._inventory

    def updateInventory(self,item,number):
        '''
        Setter for inventory dictionary

        Args:
            item: key of the dictionary
            number: value of the key (item)

        Returns:
            string showing items added

        Raises:
            N/A
        '''
        if item in self._inventory:
            self._inventory[item] += number
        else:
            self._inventory[item] = number
        return f"{number} {item}(s) added to inventory."
    
    def lootMonster(self, monster):
        pass # Not used currently in state machine

    def use_item(self, item_name):
        '''
        Consume one of the named item from inventory and apply its effect.
        Returns a log string describing what happened.
        '''
        from src.index import itemIndex
        if self._inventory.get(item_name, 0) <= 0:
            return f"No {item_name} in inventory."
        
        # Find item data by name
        item_data = next((v for v in itemIndex.values() if v[0] == item_name), None)
        if item_data is None:
            return f"Unknown item: {item_name}."
        
        item_type, effect = item_data[1], item_data[2]
        
        if item_type == "potion_hp":
            gained = min(effect, self._maxHp - self._hp)
            self._hp += gained
            result = f"Used {item_name}. Restored {gained} HP. ({self._hp}/{self._maxHp})"
        elif item_type == "potion_mp":
            gained = min(effect, self._maxMp - self._mp)
            self._mp += gained
            result = f"Used {item_name}. Restored {gained} MP. ({self._mp}/{self._maxMp})"
        else:
            return f"{item_name} can't be used."
        
        # Decrement inventory
        self._inventory[item_name] -= 1
        if self._inventory[item_name] <= 0:
            del self._inventory[item_name]
        
        return result

    def __str__(self):
        return f"Name: {self._name}\nClass: {self._hero_type}\nHP: {self.hp}/{self.maxHp}\nMP: {self.mp}/{self.maxMp}\nSkills: {self.getSkillNames()}\nInventory: {self.getInventory()}"
 

    def levelUp(self):
        self.maxHp = self.maxHp + 20
        self.hp = min(self.hp + 20, self.maxHp)
        self.maxMp = self.maxMp + 20
        self.mp = min(self.mp + 20, self.maxMp)
        if len(self._skills) != len(skillIndex):
            return True
        return False

    def recoverMana(self):
        '''
        End of every battle self._mp increases up to a max of 10

        Args:
            N/A

        Returns:
            N/A
        
        Raises:
            N/A
        '''
        if (self.maxMp-self.mp) > 10:
            self.mp += 10
        else:
            self.mp = self.maxMp
           
    def useSkill(self, monster, skillUsed):
        skillDmg = skillIndex[skillUsed][2]
        self.mp -= skillIndex[skillUsed][1]
        monster.hp -= skillDmg
        return skillDmg