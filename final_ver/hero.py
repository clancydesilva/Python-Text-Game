#123436262 - Clancy DeSilva
import random
from index import skillIndex, checkInt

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
        '''
        Getter for _hp

        Args:
            N/A

        Returns:
            _hp
        
        Raises:
            N/A
        '''
        return self._hp
    
    def setHp(self,newHp):
        '''
        Setter for _hp

        Args:
            newHp -> the new value of the variable _hp

        Returns:
            N/A

        Raises:
            TypeError -> argument must be a integer
        '''
        if type(newHp) is not int:
            raise TypeError("HP must be an integer")   
        self._hp = newHp

    def getMp(self):
        '''
        Getter for _mp

        Args:
            N/A

        Returns:
            _mp
        
        Raises:
            N/A
        '''
        return self._mp
    
    def setMp(self,newMp):
        '''
        Setter for _mp

        Args:
            newMp -> the new value of the variable _mp

        Returns:
            N/A

        Raises:
            TypeError -> argument must be a integer
        '''
        if type(newMp) is not int:
            raise TypeError("MP must be an integer")
        self._mp = newMp

    def getMaxHp(self):
        '''
        Getter for _maxHp

        Args:
            N/A

        Returns:
            _maxHp
        
        Raises:
            N/A
        '''
        return self._maxHp
    
    def setMaxHp(self,newMaxHp):
        '''
        Setter for _maxHp

        Args:
            newMaxHp -> the new value of the variable _maxHp

        Returns:
            N/A

        Raises:
            TypeError -> argument must be a integer
        '''
        if type(newMaxHp) is not int:
            raise TypeError("Max MP must be an integer")        
        self._maxHp = newMaxHp

    def getMaxMp(self):
        '''
        Getter for _maxMp

        Args:
            N/A

        Returns:
            _maxMp
        
        Raises:
            N/A
        '''
        return self._maxMp
    
    def setMaxMp(self,newMaxMp):
        '''
        Setter for _maxMp

        Args:
            newMaxMp -> the new value of the variable _maxMp

        Returns:
            N/A

        Raises:
            TypeError -> argument must be a integer
        '''
        if type(newMaxMp) is not int:
            raise TypeError("Max MP must be an integer")
        self._maxMp = newMaxMp

    def getName(self):
        '''
        Getter for _name

        Args:
            N/A

        Returns:
            _name
        
        Raises:
            N/A
        '''
        return self._name

    def setName(self,newName):
        '''
        Setter for _name

        Args:
            newName -> the new value of the variable _name

        Returns:
            N/A

        Raises:
            TypeError -> argument must be a string
        '''
        if type(newName) is not str:
            raise TypeError("Name must be a string")
        self._name = newName
    
    hp = property(getHp, setHp)
    mp = property(getMp, setMp)
    maxHp = property(getMaxHp, setMaxHp)
    maxMp = property(getMaxMp, setMaxMp)
    name = property(getName, setName)

    def getSkills(self):
        '''
        Getter for _skills in integer form (keys)

        Args:
            N/A

        Returns:
            list of integers (keys of a dict)

        Raises:
            N/A
        '''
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
    
    def updateSkills(self):
        '''
        Allows user to add a new skill (key) into self._skills (acts as a setter for _skills)

        Args:
            N/A

        Returns:
            N/A
        
        Raises:
            KeyError, if entered key doesn't exist, handled by while loop
            if Key already exists asks user to input a different skill
        '''
        print("<-------------------------Available Skills:-------------------------->")
        for n, skill in enumerate(skillIndex.keys()):
            print(f"> {skillIndex[skill][0]} ({n}) > MP Cost: {skillIndex[skill][1]}, DMG: {skillIndex[skill][2]}")
        skillNo = checkInt(input("Enter skill number you wish to add: "))
        while skillNo not in skillIndex.keys() or  skillNo in self._skills:
            if skillNo not in skillIndex.keys():
                skillNo = checkInt(input(f"Invalid input. Enter skill number you wish to add: "))
            elif skillNo in self._skills: 
                skillNo = checkInt(input(f"You already know this skill, enter a different number: "))
        self._skills.append(skillNo)
        
    def getInventory(self):
        '''
        Getter for inventory

        Args:
            N/A
        
        Returns:
            Dictionary

        Raises:
            N/A
        '''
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
    
    def lootMonster(self,monster):
        '''
        Retrieves items that can be looted by a monster object, asks user to choose if they want to loot
        if yes, gets to choose what item and adds into self._inventory

        Args:
            Monster object to be looted

        Returns:
            N/A

        Raises:
            IndexError, if item (user input number) is not in lootables list
        '''
        lootables = monster.loot
        ans = input("Do you want to loot? (Y/N): ").upper()
        while ans != "Y" and ans != "N":
            #raise ValueError("N and Y are the only valid input")
            ans = input("Invalid input. Do you want to loot? (Y/N): ").upper()
        if ans == "Y":
            for n in range(len(lootables)):
                print(f"{lootables[n]} ({n+1})")
            loot = checkInt(input("Which item do you want? (You may only choose one) (Enter number): "))
            self.updateInventory(lootables[loot-1],1)
            print(f"Item added. Your current inventory: {self.getInventory()}")
        else:
            return

    def __str__(self):
        return f"Name: {self._name}\nClass: {self._hero_type}\nHP: {self.hp}/{self.maxHp}\nMP: {self.mp}/{self.maxMp}\nSkills: {self.getSkillNames()}\nInventory: {self.getInventory()}"
 

    def levelUp(self):
        '''
        At the end of a battle, hero levels up. _maxHp, _maxMp increases by 20 and _mp, _hp increases accordingly.
        Invokes updateSkills method

        Args:
            N/A

        Returns:
            prints out new stats of object

        Raises:
            N/A
        '''
        print("You have leveled up!!")
        self.maxHp = self.maxHp + 20
        self.hp = self.hp + 20
        self.maxMp = self.maxMp + 20
        self.mp = self.mp + 20
        if len(self._skills) != len(skillIndex):
            self.updateSkills()
        else:
            print("You have learnt all possible skills")
        print(f"<----------------------------------Your Current Stats---------------------------------->\n{self}")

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
           
    def useSkill(self,monster):
        '''
        Displays user's current stats, and prompt user input for skill to use.

        Args:
            monster -> target of skill

        Returns:
            prints out skill used, enemy its used on and damage dealt

        Raises:
            ValueError, handled by while loop
        '''
        skills = self.getSkills()
        print("<----------------------------------Your Turn:---------------------------------->")
        print(f"HP: {self.hp}/{self.maxHp}\nMP: {self.mp}/{self.maxMp}\nInventory: {self.getInventory()}\nYour Skills:")
        for n in skills:
            print(f"- {skillIndex[n][0]} ({n}) > MP Cost: {skillIndex[n][1]}, DMG: {skillIndex[n][2]} ")
        
        skillUsed = checkInt(input("What skill do you want to use (enter number): "))
        while skillUsed not in skills or self.mp < skillIndex[skillUsed][1]:
            if skillUsed not in skills:
                skillUsed = checkInt(input("Invalid input. What skill do you want to use (enter number): "))
            elif self.mp < skillIndex[skillUsed][1]:
                skillUsed = checkInt(input("Not enough mana. Choose a different skill (enter number): "))
        skillDmg = skillIndex[skillUsed][2]
        self.mp -= skillIndex[skillUsed][1]
        monster.hp -= skillDmg
        print(f"{self._name} used {skillIndex[skillUsed][0]} and dealt {skillDmg} damage to {monster.getType()}")