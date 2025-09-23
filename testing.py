from program import Hero, Goblin, Map

#character creation
hero1 = Hero(100, 100, [], {}, "Hero1", "Warrior")
# hero1.updateSkills()
# print(f"Current Skills: {hero1.getSkills()}")

# print(f"old hp: {hero1.hp}")
# hero1.hp = hero1.hp + 20
# print(f"new hp: {hero1.hp}")
# print(f"old mp: {hero1.mp}")
# hero1.mp = hero1.mp - 20
# print(f"new mp: {hero1.mp}")

mon1 = Goblin()
#print(mon1.displayLoot())
# hero1.getInventory()
# print(mon1.displayLoot())
# hero1.lootMonster(mon1)
# print(f"Current inventory: {hero1.getInventory()}")

gameMap = Map()
gameMap.createMap()

