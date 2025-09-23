#123436262 - Clancy DeSilva
import random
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
            raise TypeError("<hp> and <mp> must all be int")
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
        
        self._hp = newHp

    def getMp(self):
        return self._mp
    
    def setMp(self,newMp):
        self._mp = newMp

    def getMaxHp(self):
        return self._maxHp
    
    def setMaxHp(self,newMaxHp):
        self._maxHp = newMaxHp

    def getMaxMp(self):
        return self._maxMp
    
    def setMaxMp(self,newMaxMp):
        self._maxMp = newMaxMp

    def getName(self):
        return self._name

    def setName(self,newName):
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
        get the name of the dictionary in another file. self._skills contains the keys#

        Args:
            N/A

        Returns:
            List of strings

        Raises:
            N/A
        '''
        from index import skillIndex
        skills = []
        for n in self._skills:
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
        '''
        from index import skillIndex
        availableSkills = [f"{skillIndex[skill][0]} ({n})" for n, skill in enumerate(skillIndex.keys())]
        print(availableSkills)
        skillNo = int(input("Enter skill number you wish to add: "))
        while skillNo not in skillIndex.keys():
            skillNo = int(input(f"Invalid input. Enter skill number you wish to add: "))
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
            loot = int(input("Which item do you want? (You may only choose one) (Enter number): "))
            self.updateInventory(lootables[loot-1],1)
            print(f"Item added. Your current inventory: {self.getInventory()}")
        else:
            return
    
    def levelUp(self):
        '''
        At the end of a battle, hero levels up. _maxHp, _maxMp increases by 20 and _mp, _hp increases accordingly.
        Invokes updateSkills methods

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
        self.updateSkills()
        print(f"""<----------------------------------Your Current Stats---------------------------------->
              Health: {self.hp}/{self.maxHp}
              Mana: {self.mp}/{self.maxMp}
              Skills: {self.getSkillNames()}
              Inventory: {self.getInventory()}""")
    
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
        
    def __str__(self):
        return f"Name: {self._name}\nClass: {self._hero_type}\nHP: {self.hp}/{self.maxHp}\nMP: {self.mp}/{self.maxMp}\nSkills: {self.getSkillNames()}\nInventory: {self.getInventory()}"
    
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
        from index import skillIndex
        skills = self.getSkills()
        print("<----------------------------------Your Turn:---------------------------------->")
        print(f"HP: {self.hp}/{self.maxHp}\nMP: {self.mp}/{self.maxMp}\nInventory: {self.getInventory()}\nYour Skills:")
        for n in skills:
            print(f"- {skillIndex[n][0]} > Damage: {skillIndex[n][2]} ({n})")
        skillUsed = int(input("What skill do you want to use (enter number): "))
        while skillUsed not in skills:
            skillUsed = int(input("Invalid input. What skill do you want to use (enter number): "))
        while self.mp < skillIndex[skillUsed][1]:
            skillUsed = int(input("Not enough mana. Choose a different skill (enter number): "))
        skillDmg = skillIndex[skillUsed][2]
        self.mp -= skillIndex[skillUsed][1]
        monster.hp -= skillDmg
        print(f"{self._name} used {skillIndex[skillUsed][0]} and dealt {skillDmg} damage to {monster.getType()}")

class Monster(object):
    def __init__(self, enemy_type):
        self._enemy_type = enemy_type

    def getType(self):
        return self._enemy_type
    
    def useSkill(self,hero):
        '''
        Similar to useSkill for Hero object but chooses skill at random rather than user input

        Args:
            hero -> target of the skill

        Returns:
            prints enemy that attacked, skill used, damage dealt and to whom
        
        Raises:
            N/A
        '''
        from index import enemySkillIndex
        print("<----------------------------------Enemy Turn:---------------------------------->")
        skillUsed = random.choice(self.skills)
        skillDmg = enemySkillIndex[skillUsed][2]
        self.mp -= enemySkillIndex[skillUsed][1]
        hero.hp -= skillDmg
        print(f"{self.getType()} used {enemySkillIndex[skillUsed][0]} and dealt {skillDmg} damage to {hero._name}")

    def __str__(self):
        return self._enemy_type

class Goblin(Monster):
    def __init__(self):
        super().__init__("Goblin")
        self.hp = random.randint(80,100)
        self.mp = 100
        self.loot = ["Dirty Rag","Animal Fang"]
        self.skills = [1,3]
        
class Skeleton(Monster):
    def __init__(self):
        super().__init__("Skeleton")
        self.hp = random.randint(60,80)
        self.mp = 100
        self.loot = ["Broken Bow","Bone"]
        self.skills = [1,2]

class Rest(object):
    def __init__(self, hpRecover):
        self.hpRecover = hpRecover
    
    def heal(self,hero):
        hpLost = hero.maxHp - hero.hp
        if hpLost <= self.hpRecover:
            hero.hp += self.hpRecover
            print(f"Recovered {self.hpRecover}hp, current hp: {hero.hp}/{hero.maxHp}")
        else:
            hero.hp = hero.maxHp
            print(f"Recovered {hpLost}hp, current hp: {hero.hp}/{hero.maxHp}")

    def __str__(self):
        return "Rest Chamber"
    
    #def sellItems(self):

    #def buyItems(self):

class Map(object):
    def __init__(self):
        self._stages = 15

    def createMap(self):
        '''
        Creates the stages that the hero will be fighting in, chooses at random from a pool of Monster objects and every
        4th stage is a Rest object that recovers hero's hp

        Args:
            N/A

        Returns:
            N/A
        
        Raises:
            N/A
        '''
        self._map = []
        monsterPool = [Goblin,Skeleton]
        enemyCounter = 0
        restCounter = 0
        for _ in range(self._stages):
            if enemyCounter == 3: #try to make random
                rest = Rest(random.randint(10,40))
                self._map.append(rest)
                restCounter += 1
                enemyCounter = 0
            else:
                enemy_class = random.choice(monsterPool)
                enemy = enemy_class()
                self._map.append(enemy)
                enemyCounter += 1

    def getMap(self):
        return self._map
        
    def showMap(self):
        print([chamber.__str__() for chamber in self._map])

def playGame(map:Map, hero:Hero):
    '''
    Runs the game, providing a encounters for the Hero object (either Monster or Rest objects). Function ends when 
    '''
    print(f"You have entered a dungeon. Keep a look out for monsters and keep an eye on your HP and MP")
    for mon in map:
        if type(mon) is Rest:
            print("<----------------------------------You have encountered a Rest Chamber---------------------------------->")
            print("Healing Character!!")
            mon.heal(hero) #mon = rest
        else:
            print(f"<----------------------------------You have encountered a {mon.getType()}---------------------------------->")
            while hero.hp > 0 and mon.hp > 0:
                hero.useSkill(mon)
                print(f"Enemy Health: {mon.hp}")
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
    #myMap.showMap()
    hero1 = Hero(100,100,[],{},"Klanxi","Mage")

    playGame(myMap.getMap(), hero1)
    # while hero1.hp > 0 and mon1.hp > 0:
    #     hero1.useSkill(mon1)
    #     print(f"Enemy Health: {mon1.hp}")
    #     if mon1.hp >= 0:
    #         mon1.useSkill(hero1)

    # print(f"{mon1.getType()} has been defeated")
    # hero1.levelUp()
    # hero1.lootMonster(mon1)

