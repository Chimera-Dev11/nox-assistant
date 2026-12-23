"""The premade widgets, as recipes. Writes premade.json. Run: python3 tools/make_premade.py

A recipe is a name and some blocks. The kinds of blocks, and what they use:
count    label, unit, number (the goal, 0 for none), step, daily        a number with + and -
list     items, daily                                                    boxes to check
pick     items, label (the button)                                       picks one for you
show     items, text (tap, hour or day)                                  one at a time
buttons  items ("Name = what to say to Nox")                             tap to run it
timer    label, number (minutes)                                         starts a timer
until    label, text ("12/25")                                           days left
math     items ("Bill = 20"), text ("Tip = {Bill} * 0.15; ...")          a small calculator
log      label, unit                                                     one number a day, and the last 7 days
mood     items                                                           pick one a day
text     text      write  label      table  items ("left = right")"""
import json
from pathlib import Path

OUT = []


def w(name, hint, group, size, icon, color, words, *blocks):
    OUT.append({"id": name.lower().replace("'", "").replace(" ", "-"), "name": name, "hint": hint, "group": group, "size": size,
                "icon": icon, "color": color, "words": words.split("|"), "blocks": list(blocks)})


def b(kind, *items, **more):
    return {"kind": kind, **({"items": list(items)} if items else {}), **more}


# ---- everyday
w("Morning list", "Start the day right", "Everyday", "l", "sun", "moon", "morning list|morning routine|morning checklist|get ready", b("list", "Make the bed", "Brush teeth", "Get dressed", "Eat breakfast", "Pack my bag", daily=True))
w("Night list", "Before you sleep", "Everyday", "l", "moon", "night", "night list|night routine|bedtime|night checklist", b("list", "Brush teeth", "Clothes for tomorrow", "Pack my bag", "Charge my phone", "Lights out", daily=True))
w("Chores", "Starts over every day", "Everyday", "l", "home", "sky", "chores|chore list|house work", b("list", "Clean my room", "Take out the trash", "Do the dishes", "Feed the pets", daily=True))
w("Shopping list", "Check it off at the store", "Everyday", "l", "bag", "mint", "shopping|shopping list|groceries|grocery list", b("list", "Milk", "Eggs", "Bread", "Fruit"))
w("Trip packing", "Don't forget the charger", "Everyday", "l", "backpack", "sky", "packing|packing list|trip|travel|vacation list", b("list", "Clothes", "Toothbrush", "Charger", "Headphones", "Snacks", "Passport or ID"))
w("Top three", "The 3 things that matter today", "Everyday", "m", "star", "moon", "top three|top 3|three things|most important", b("list", "First thing", "Second thing", "Third thing", daily=True))
w("Christmas", "Days until December 25", "Everyday", "m", "party", "coral", "christmas|navidad", b("until", label="Christmas", text="12/25"))
w("New Year", "Days until January 1", "Everyday", "m", "spark", "night", "new year|new years", b("until", label="New Year", text="1/1"))
w("Halloween", "Days until October 31", "Everyday", "m", "moon", "coral", "halloween", b("until", label="Halloween", text="10/31"))
w("My birthday", "Put your day in it", "Everyday", "m", "cake", "violet", "birthday|my birthday|birthday countdown", b("until", label="my birthday", text="6/1"))
w("What to eat", "Can't decide? Tap it", "Everyday", "m", "pan", "coral", "what to eat|dinner|lunch|food picker|what should i eat", b("pick", "Tacos", "Pizza", "Pasta", "Burgers", "Sushi", "Soup", "Sandwiches", "Rice and chicken", "Quesadillas", "Breakfast for dinner", label="Pick my food"))
w("What to watch", "Picks a kind of movie", "Everyday", "m", "film", "night", "what to watch|movie|movie night|show picker", b("pick", "Something funny", "A scary one", "Animated", "Space", "A true story", "Superheroes", "An old classic", "A mystery", "Nature", "Something you've seen 10 times", label="Pick for us"))
w("Pet care", "Food, water, walk", "Everyday", "m", "paw", "mint", "pet|pets|dog|cat|feed the dog|feed the cat", b("list", "Food", "Fresh water", "Walk or play", daily=True))
w("Plants", "Who got water?", "Everyday", "m", "leaf", "mint", "plants|plant|water the plants|garden", b("list", "Kitchen plant", "Window plant", "Outside", daily=True))
w("One good thing", "Write one every day", "Everyday", "m", "heart", "violet", "gratitude|good thing|thankful|grateful", b("write", label="Something good that happened today"))
# ---- health
w("Water", "Glasses today", "Health", "m", "drop", "sky", "water|drink water|glasses of water|hydration", b("count", label="Glasses today", unit="glasses", number=8, daily=True))
w("Push-ups", "Ten at a time", "Health", "m", "bolt", "coral", "push-ups|pushups|push ups|pushup|workout", b("count", label="Push-ups today", unit="push-ups", number=50, step=10, daily=True))
w("Steps", "Type your steps, see the week", "Health", "l", "steps", "mint", "steps|step counter|walking", b("log", label="Steps today", unit="steps"))
w("Sleep", "Hours you slept, all week", "Health", "l", "moon", "night", "sleep|hours i slept|hours of sleep|how long i sleep", b("log", label="Hours last night", unit="hours"))
w("Mood", "One tap a day", "Health", "m", "heart", "violet", "mood|how i feel|feelings", b("mood", "Great", "Good", "Okay", "Bad"))
w("Eye break", "Look far away for 20 seconds", "Health", "m", "clock", "sky", "eye break|eyes|screen break|20 20 20", b("text", text="Every 20 minutes, look at something far away for 20 seconds."), b("timer", label="Eye break", number=20))
w("Brush teeth", "Two whole minutes", "Health", "m", "timer", "mint", "brush teeth|toothbrush|teeth", b("timer", label="Brush teeth", number=2))
w("Stretch", "A stretch for right now", "Health", "m", "wave", "moon", "stretch|stretches|stretching", b("pick", "Reach for the sky, 10 seconds", "Touch your toes", "Roll your shoulders 10 times", "Turn your head side to side", "Shake out your hands", "Stand on one leg", "Open your arms wide", "Twist left, then right", label="Give me a stretch"))
# ---- money
w("Tip", "Bill, tip and each person", "Money", "l", "calculator", "moon", "tip|tip calculator|split the bill", b("math", "Bill = 40", "Tip % = 15", "People = 2", text="Tip $ = {Bill} * {Tip %} / 100; Total $ = {Bill} * (1 + {Tip %} / 100); Each $ = {Bill} * (1 + {Tip %} / 100) / {People}"))
w("Sale price", "What it costs after the discount", "Money", "l", "bag", "coral", "sale|discount|sale price|percent off", b("math", "Price = 60", "Off % = 25", text="You pay $ = {Price} * (1 - {Off %} / 100); You save $ = {Price} * {Off %} / 100"))
w("Price with tax", "The real price", "Money", "l", "coin", "sky", "tax|sales tax|price with tax", b("math", "Price = 50", "Tax % = 7.75", text="Tax $ = {Price} * {Tax %} / 100; Total $ = {Price} * (1 + {Tax %} / 100)"))
w("Saving up", "Watch it grow", "Money", "m", "coin", "mint", "saving|savings|save money|saving up|money goal|piggy bank", b("count", label="Saved so far", unit="$", number=200, step=5))
w("How long to save", "Weeks until you can buy it", "Money", "l", "calendar", "violet", "how long to save|weeks to save|afford", b("math", "It costs = 300", "I have = 40", "Every week = 20", text="Weeks = ({It costs} - {I have}) / {Every week}; Months = ({It costs} - {I have}) / {Every week} / 4.35"))
w("Car wash money", "$20 a car", "Money", "m", "car", "sky", "car wash|wash cars|washing cars", b("count", label="Earned this month", unit="$", number=100, step=20))
w("What I sell", "Price, cost and what you keep", "Money", "l", "bag", "mint", "profit|sell|selling|business", b("math", "Price = 15", "Costs me = 6", "Sold = 10", text="Each one $ = {Price} - {Costs me}; I keep $ = ({Price} - {Costs me}) * {Sold}"))
# ---- learn
w("Spanish word", "A new one every day", "Learn", "m", "bubble", "coral", "spanish word|spanish|word of the day in spanish|learn spanish", b("show", "el puente: the bridge", "la llave: the key", "el tornillo: the screw", "la pantalla: the screen", "el ruido: the noise", "la nube: the cloud", "el sueño: the dream", "la tienda: the store", "el relámpago: the lightning", "la herramienta: the tool", "el camino: the path", "la sombra: the shadow", "el ladrillo: the brick", "la leyenda: the legend", "el bosque: the forest", "la regla: the rule", "el mensaje: the message", "la estrella: the star", "el horno: the oven", "la velocidad: the speed", "el equipo: the team", "la respuesta: the answer", "el imán: the magnet", "la receta: the recipe", "el tesoro: the treasure", "la isla: the island", "el cohete: the rocket", "la mitad: the half", "el espejo: the mirror", "la huella: the footprint", text="day"))
w("Big word", "Sound smart, one word a day", "Learn", "m", "book", "violet", "big word|word of the day|vocabulary|new word", b("show", "Meticulous: very careful about small details", "Resilient: gets back up after something hard", "Ambiguous: can mean more than one thing", "Candid: honest and direct", "Tedious: long, slow and boring", "Novel: new and different", "Vivid: bright and clear, like you're there", "Reluctant: not really wanting to do it", "Obsolete: old and not used anymore", "Persistent: keeps trying", "Subtle: hard to notice", "Versatile: good at many things", "Inevitable: going to happen no matter what", "Skeptical: not sure it's true", "Concise: short and clear", "Abundant: more than enough", "Diligent: works hard and carefully", "Eloquent: speaks beautifully", "Frugal: careful with money", "Tranquil: calm and quiet", "Peculiar: strange in an interesting way", "Plausible: could be true", "Arduous: very hard and tiring", "Benevolent: kind and helpful", text="day"))
w("Grade average", "Four grades, one number", "Learn", "l", "numbers", "sky", "grade average|grades|average|gpa", b("math", "First = 90", "Second = 85", "Third = 78", "Fourth = 94", text="Average = ({First} + {Second} + {Third} + {Fourth}) / 4"))
w("Test score", "Right answers to a percent", "Learn", "l", "check", "mint", "test score|score to percent|percent grade", b("math", "Right = 17", "Questions = 20", text="Percent = {Right} / {Questions} * 100; Wrong = {Questions} - {Right}"))
w("Study time", "Work 25, rest 5", "Learn", "m", "brain", "coral", "study|study timer|study time", b("timer", label="Study", number=25), b("timer", label="Break", number=5))
w("Reading log", "Pages you read each day", "Learn", "l", "book", "moon", "reading|reading log|pages|books", b("log", label="Pages today", unit="pages"))
w("Planets", "All 8, in order, with moons", "Learn", "l", "globe", "night", "planets|solar system|moons", b("table", "Mercury = 0 moons", "Venus = 0 moons", "Earth = 1 moon", "Mars = 2 moons", "Jupiter = about 100", "Saturn = over 270", "Uranus = 28 or more", "Neptune = 16"))
w("Roman numbers", "I to M", "Learn", "l", "numbers", "coral", "roman numbers|roman numerals|roman", b("table", "I = 1", "V = 5", "X = 10", "L = 50", "C = 100", "D = 500", "M = 1000"))
w("Shape math", "Area and volume rules", "Learn", "l", "ruler", "violet", "area|volume|geometry|shape math|formulas", b("table", "Rectangle = long × wide", "Triangle = base × tall ÷ 2", "Circle area = 3.14 × r × r", "Circle around = 6.28 × r", "Box = long × wide × tall", "Cylinder = 3.14 × r × r × tall"))
# ---- code and computers
w("Git commands", "The ones you use", "Code", "l", "code", "night", "git|git commands|github commands", b("table", "git status = what changed", "git add . = pick everything", "git commit -m = save it", "git push = send it", "git pull = get the newest", "git log = the history"))
w("Terminal commands", "Get around with the keyboard", "Code", "l", "terminal", "night", "terminal commands|linux commands|bash|command line", b("table", "ls = what's here", "cd name = go in", "cd .. = go back", "pwd = where am I", "mkdir name = new folder", "cat file = read it", "man ls = the manual"))
w("Ports", "Who lives at which number", "Code", "l", "server", "sky", "ports|port numbers|network ports", b("table", "22 = SSH", "53 = DNS", "80 = HTTP", "443 = HTTPS", "3306 = MySQL", "8080 = other web stuff", "25565 = Minecraft"))
w("Web errors", "404 and friends", "Code", "l", "browser", "coral", "http codes|error codes|404|web errors", b("table", "200 = OK", "301 = It moved", "401 = Sign in first", "403 = Not allowed", "404 = Not found", "429 = Too many tries", "500 = Server broke"))
w("Bug hunt", "Before you ask for help", "Code", "l", "search", "mint", "debug|debugging|bug|bug hunt", b("list", "Read the whole error", "What changed last?", "Print the values", "Try the smallest version", "Explain it to the moon"))
w("Project ideas", "What to build next", "Code", "m", "rocket", "violet", "project ideas|coding ideas|what to build|app ideas", b("pick", "A clock that's wrong on purpose", "A Discord bot that tells jokes", "A game with one button", "A page that guesses your number", "A tiny drawing app", "A password strength checker", "A quiz about your friends", "A weather page for Mars", "A to-do list that gets angry", "A maze that builds itself", label="Give me an idea"))
# ---- make
w("Print cost", "What a 3D print costs", "Make", "l", "printer", "sky", "print cost|3d print cost|filament cost|filament", b("math", "Grams = 45", "Spool $ = 20", "Hours = 3", text="Plastic $ = {Grams} * {Spool $} / 1000; Power $ = {Hours} * 0.12 * 0.3; Total $ = {Grams} * {Spool $} / 1000 + {Hours} * 0.12 * 0.3"))
w("Print checklist", "Before you press print", "Make", "l", "printer", "mint", "print checklist|3d print checklist|before printing", b("list", "Right filament", "Clean plate", "Enough on the spool", "Supports if it needs them", "Watch the first layer", daily=True))
w("LED resistor", "So it doesn't burn out", "Make", "l", "bolt", "coral", "resistor|led|led resistor|ohms law|ohm", b("math", "Battery V = 5", "LED V = 2", "Current mA = 15", text="Ohms = ({Battery V} - {LED V}) / ({Current mA} / 1000); Watts = ({Battery V} - {LED V}) * {Current mA} / 1000"))
w("Beat math", "Delay times for your song", "Make", "l", "headphones", "violet", "bpm|delay time|beat math|music production", b("math", "BPM = 140", text="1/4 ms = 60000 / {BPM}; 1/8 ms = 30000 / {BPM}; 1/16 ms = 15000 / {BPM}; 8 bars, seconds = 60 / {BPM} * 32"))
w("Song idea", "A feeling and a place to start", "Make", "m", "music", "coral", "song idea|song ideas|beat idea|music idea", b("pick", "Driving at night, slow and warm", "The last level of a game", "Rain on a tin roof", "A robot in love", "Summer that won't end", "Only 3 notes", "Drums first, melody last", "A phone ringing in the beat", "Underwater", "Start with the ending", label="Give me one"))
w("Draw this", "Something to draw", "Make", "m", "palette", "moon", "drawing idea|drawing ideas|draw this|what to draw", b("pick", "A cat driving a truck", "Your shoe, but alive", "A city on a turtle", "The moon at school", "A sandwich with wings", "Your room from above", "A robot making breakfast", "A tiny door in a tree", "A shark in a suit", "The view from a kite", label="What should I draw?"))
w("Story starter", "The first line is free", "Make", "m", "feather", "violet", "story|story starter|story idea|writing idea", b("pick", "The map was wrong on purpose.", "Nobody had opened locker 214 in ten years.", "The robot asked for a day off.", "It snowed inside the library.", "My shadow left without me.", "The last train had no driver.", "The cat finally answered.", "We found the switch that turns off the moon.", label="Start a story"))
w("Video ideas", "For when you're stuck", "Make", "m", "video", "sky", "video idea|video ideas|youtube idea|content idea", b("pick", "I built it with $10", "My setup, but honest", "Beating a game with one rule", "24 hours of learning one thing", "I let my brother pick", "Fixing something broken", "The worst way to do it", "One day, one app", "Things I wish I knew", "Making the smallest version", label="Give me one"))
# ---- play
w("Would you rather", "No wrong answers", "Play", "m", "question", "violet", "would you rather", b("show", "Fly slowly, or run super fast?", "Live in Minecraft, or in Mario?", "Always be 10 minutes late, or 20 minutes early?", "Talk to animals, or speak every language?", "Never use a phone again, or never eat candy again?", "Have a robot, or have a dragon?", "Be invisible, or read minds?", "Only whisper, or only shout?", "Live on the moon, or under the sea?", "Have no homework, or have no chores?", "Go back in time, or see the future?", "Have three hands, or three eyes?", text="tap"))
w("Charades", "Act it out, no talking", "Play", "m", "buddy", "coral", "charades|act it out", b("pick", "Brushing a lion's teeth", "Walking on the moon", "A robot running out of battery", "Stuck in a tiny box", "Fishing and catching a shoe", "A chicken crossing the road", "Making a huge pizza", "Losing at a video game", "Playing the piano badly", "A cat seeing water", "Riding a roller coaster", "Being a statue", label="Next one"))
w("Silly dares", "Safe and very silly", "Play", "m", "party", "moon", "dare|dares|truth or dare", b("pick", "Talk like a robot for 1 minute", "Do your best chicken walk", "Say the alphabet backwards", "Sing what you ate today", "Draw a cat with your eyes closed", "Make everybody laugh in 30 seconds", "Hop on one foot for 20 seconds", "Tell a joke with a serious face", "Be a news reporter for this room", "Freeze until someone says your name", label="Give me a dare"))
w("Scoreboard", "Two teams", "Play", "l", "ball", "sky", "score|scoreboard|keep score|points", b("count", label="Team one", unit="points"), b("count", label="Team two", unit="points"))
w("Truth questions", "Get to know people", "Play", "m", "bubble", "mint", "truth|questions to ask|icebreaker", b("show", "What's the funniest thing that happened to you?", "What would you do with a free day?", "What's a food you'll never eat?", "Which game have you played the most?", "What are you weirdly good at?", "What would you name a boat?", "What's the best gift you ever got?", "What would your robot do for you?", "What scared you when you were little?", "Where would you go right now?", text="tap"))
w("Nether math", "Overworld to Nether and back", "Minecraft", "l", "block", "coral", "nether|nether portal|portal calculator|nether math", b("math", "X = 800", "Z = -400", text="Nether X = {X} / 8; Nether Z = {Z} / 8; Overworld X = {X} * 8; Overworld Z = {Z} * 8"))
w("Ore levels", "The best height to mine", "Minecraft", "l", "pick", "sky", "ore levels|ores|best y level|diamonds level|where to mine", b("table", "Diamond = Y -59", "Redstone = Y -59", "Lapis = Y 0", "Gold = Y -16", "Iron = Y 16", "Copper = Y 48", "Coal = Y 96"))
w("What to build", "A Minecraft build idea", "Minecraft", "m", "block", "mint", "minecraft build|build idea|build ideas|what to build in minecraft", b("pick", "A house inside a tree", "A bridge with shops on it", "A lighthouse", "An upside-down house", "A secret base behind a waterfall", "A giant chicken", "A train station", "A floating island farm", "A library with a hidden door", "A castle that's half sunk", label="Give me a build"))
w("Survival start", "Your first day", "Minecraft", "l", "pick", "moon", "survival|minecraft first day|minecraft checklist", b("list", "Wood and a crafting table", "Stone tools", "Food", "A bed", "Coal and torches", "Iron"))
w("Minecraft challenge", "Make it harder", "Minecraft", "m", "gamepad", "coral", "minecraft challenge|minecraft challenges", b("pick", "No jumping", "Live only in the ocean", "Eat only fish", "Never sleep", "Build only with one color", "No crafting table for 10 minutes", "Stay above Y 100", "Every chest must be hidden", "Trade for everything", "One heart brave: no armor", label="Challenge me"))
w("Farm timer", "Come back when it's grown", "Minecraft", "m", "leaf", "mint", "farm timer|crops|wheat|minecraft farm", b("timer", label="Farm", number=20), b("timer", label="Furnaces", number=10))
# ---- mac
w("My sites", "Tap to open", "Mac", "m", "globe", "sky", "my sites|websites|site buttons|bookmarks", b("buttons", "YouTube = open YouTube", "Google = open Google", "GitHub = open GitHub", "Gmail = open Gmail"))
w("Mac buttons", "Quick things for this Mac", "Mac", "m", "laptop", "night", "mac buttons|quick buttons|mac shortcuts", b("buttons", "Mute = mute", "Screenshot = take a screenshot", "Dark mode = dark mode", "Hide all = hide everything"))
w("Game time", "Everything you need to play", "Mac", "m", "gamepad", "violet", "game time|gaming buttons|gaming|games buttons", b("buttons", "Minecraft = open Minecraft", "Roblox = open Roblox", "Discord = open Discord", "Spotify = open Spotify"))
w("Volume buttons", "Loud, middle or off", "Mac", "m", "speaker", "moon", "volume buttons|volume", b("buttons", "Quiet = volume 20", "Middle = volume 50", "Loud = volume 80", "Mute = mute"))
w("Ask the moon", "Things he can do for you", "Mac", "m", "moon", "night", "moon buttons|moon tricks|make him dance", b("buttons", "Say hi = say hi", "Be cool = be cool", "Get furious = get furious", "Joke = tell me a joke"))
w("Cooking timers", "Three things on the stove", "Tools", "l", "pan", "coral", "cooking|cooking timer|egg|pasta timer|kitchen", b("timer", label="Eggs", number=8), b("timer", label="Pasta", number=10), b("timer", label="Oven", number=20))

if __name__ == "__main__":
    ids = [x["id"] for x in OUT]
    assert len(ids) == len(set(ids))
    (Path(__file__).resolve().parent.parent / "premade.json").write_text("[\n" + ",\n".join(json.dumps(x, ensure_ascii=False, separators=(",", ":")) for x in OUT) + "\n]\n")
    print(len(OUT), "premade widgets")
