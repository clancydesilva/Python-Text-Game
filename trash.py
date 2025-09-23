# class Monster(Character):
#     def __init__(self, type, hp, mp, skills):
#         super().__init__(hp, mp, skills)
#         self._type = type
    
#     def displayLoot(self):
#         if self._type == "Goblin":
#             self._loot = ["Dirty Rag","Animal Fang"]
#             self._skills = ["Jab","Poison Stab"]
#         elif self._type == "Skeleton":
#             self._loot = ["Broken Bow","Bone"]
#             self._skills = ["Jab","Arrow"]
#         return self._loot

#     def addSkill(self,name):
#         from index import enemySkillIndex
#         for skill in enemySkillIndex.keys():
#             if skill[0] == name:
#                 self._skills.append(skill)

# class Character(object):
#     def __init__(self, hp, mp, skills):
#         self._hp = hp
#         self._mp = mp
#         self._skills = skills #list

#     def getHp(self):
#         return self._hp
    
#     def setHp(self,newHp):
#         self._hp = newHp

#     def getMp(self):
#         return self._mp
    
#     def setMp(self,newMp):
#         self._hp = newMp

#     def getSkills(self):
#         from index import skillIndex
#         skills = []
#         for n in self._skills:
#             skills.append(skillIndex[n][0])
#         return skills
    
#     def updateSkills(self):
#         from index import skillIndex
#         availableSkills = [f"{skillIndex[skill][0]} ({n+1})" for n, skill in enumerate(skillIndex.keys())]
#         print(availableSkills)
#         skillNo = int(input("Enter skill number you wish to add: "))
#         self._skills.append(skillNo)

#     hp = property(getHp, setHp)
#     mp = property(getMp, setMp)
