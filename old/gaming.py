from index import skillIndex
class Hero():
    def __init__(self, name, type, hp, mp, skills, inventory):
        self.name = name
        self.type = type
        self.health = hp
        self.mana = mp
        self.skills = skills
        self.inventory = inventory
        
    def calcBattlePower(self):
        bp = self.health * (self.mana * 0.5)
        return bp
    
    def getSkills(self):
        skills = []
        for skill in self.skills:
            skills.append(f"{skillIndex[skill][0]} ({int(skill)})")
        return skills

class Monster(Hero):
    def __init__ (self, name, type, hp, mp, skills, inventory):
        super().__init__(name, type, hp, mp, skills, inventory)
    


    # def __init__ (self, type, hp, mp, skills, inventory):
    #     self.type = type
    #     self.health = hp
    #     self.mana = mp
    #     self.skills = skills
    #     self.inventory = inventory

    # def calcBattlePower (self):
    #     bp = self.health * (self.mana * 0.5)
    #     return bp

    # def getStats(self):
    #     stats = {}
    #     stats["Class"] = self.type
    #     stats["Health"] = self.health
    #     stats["Mana"] = self.mana
    #     stats["Skills"] = self.skills
    #     return stats
    
    #def getLoot(self):