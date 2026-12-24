"""A pretend Mac to practice normal tasks in: real folders in a temporary place, and pretend windows with buttons, boxes and pop-ups.
python3 tests/mac.py          the score, for the practice tasks and for the final test he isn't tuned on"""
import atexit, collections, os, shutil, sys, tempfile, zipfile
from pathlib import Path
ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))
import nox

FILES = {"Downloads": ["song.mp3", "math worksheet.pdf", "volcano photo.png", "old essay.docx", "Screenshot 1.png", "Screenshot 2.png", "setup.dmg", "project.zip"],
         "Desktop": ["todo.txt", "Screenshot 3.png"], "Documents": ["science report.docx", "budget.xlsx", "budget old.xlsx"], "Pictures": ["dog.jpg"], "Movies": [], "Music": []}


class Mac:
    """Starts over for every task."""
    def __init__(self, patch):
        self.home, self.ran, self.said = Path(tempfile.mkdtemp()), [], []
        atexit.register(shutil.rmtree, self.home, True)
        for name, value in list(vars(nox).items()):
            if isinstance(value, Path) and value.is_relative_to(ROOT):
                patch(nox, name, self.home / "nox" / value.relative_to(ROOT))
        (self.home / "nox").mkdir()
        for f in ("words.json", "premade.json", "verses.txt", "guard.bin", "guard2.bin", "taught.json"):
            shutil.copy(ROOT / f, self.home / "nox" / f)
        patch(nox, "HOME", self.home)
        patch(nox, "FOLDERS", {k: self.home / k.title() for k in nox.FOLDERS})
        at = 1000
        for folder, names in FILES.items():
            (self.home / folder).mkdir()
            for n in names:
                p = self.home / folder / n
                if n.endswith(".zip"):
                    with zipfile.ZipFile(p, "w") as z:
                        z.writestr("notes/a.txt", "hi")
                        z.writestr("b.txt", "yo")
                else:
                    p.write_text("x" * (at if n != "setup.dmg" else 90000))
                at += 10
                os.utime(p, (at, at))
        done = collections.namedtuple("Done", "returncode stdout stderr")
        patch(nox.subprocess, "run", lambda cmd, **k: (self.ran.append(cmd), done(0, "", ""))[1])
        patch(nox, "installed_apps", lambda: {"Spotify": "/A/Spotify.app", "Notes": "/A/Notes.app", "Safari": "/A/Safari.app"})
        patch(nox, "minecraft_pid", lambda: None)
        patch(nox, "online", lambda: True)
        patch(nox, "pause", lambda s: None)
        patch(nox, "front_app", lambda: ("Safari", 5))
        patch(nox, "Screen", lambda pid: self.screen)
        patch(nox, "Keyboard", lambda pid, name="": self)
        patch(nox, "ask_model", lambda *a, **k: (_ for _ in ()).throw(nox.NoxError("asked the AI")))
        patch(nox, "post", lambda *a, **k: (_ for _ in ()).throw(nox.NoxError("asked the AI")))
        self.screen = Page([])
        nox.SHELF.taught = nox.SHELF.missed = nox.SHELF.it = None
        nox.PENDING.clear()
        nox.JOB.depth, nox.JOB.waits = 0, False

    def files(self):
        """{"Downloads/song.mp3", ...}, without what's in Trash."""
        return {str(p.relative_to(self.home)) for f in FILES for p in (self.home / f).rglob("*")}

    def tell(self, *lines):
        """Says these one after another. Gives back the last answer."""
        out = ""
        for t in lines:
            try:
                out = str(nox.handle(t))
            except Exception as e:
                out = f"No: {e}"
            self.said.append(out)
        return out

    def key(self, code, text=None, flags=0):
        self.screen.keys.append((code, flags))
        if code == 53:
            self.screen.close()

    def type(self, text):
        if self.screen.focus:
            self.screen.focus["value"] = self.screen.focus.get("value", "") + text

    def chat(self, line):
        self.type(line)


class Page(nox.Screen):
    """A window made of dicts: {"role", "title", "in": [...]}."""
    def __init__(self, items):
        self.app = {"role": "AXWindow", "in": items}
        self.pressed, self.keys, self.focus = [], [], None

    def window(self):
        return self.app

    def get(self, item, what):
        if what == "AXFocusedUIElement":
            return self.focus
        return {"AXRole": item.get("role"), "AXTitle": item.get("title"), "AXDescription": item.get("label"), "AXPlaceholderValue": item.get("hint"), "AXSubrole": item.get("sub"),
                "AXChildren": item.get("in"), "AXValue": item.get("text", item.get("value"))}.get(what)

    def press(self, item):
        self.pressed.append(item.get("title") or item.get("label"))
        item["hit"] = True
        if item.get("closes"):
            self.close()

    def point(self, item):
        self.focus = item
        return True

    def close(self):
        self.app["in"] = [i for i in self.app["in"] if i.get("role") not in ("AXSheet", "AXDialog")]


button = lambda title, **k: {"role": "AXButton", "title": title, **k}
box = lambda title="", **k: {"role": "AXTextField", "title": title, "value": "", **k}
words = lambda text: {"role": "AXStaticText", "text": text}
popup = lambda *inside: {"role": "AXSheet", "in": list(inside)}


def moved(old, new):
    return lambda m: old not in m.files() and new in m.files()


# (what to say, did it work?). "yes" is said when he asks
TASKS = [
    (["move the math worksheet to my documents"], moved("Downloads/math worksheet.pdf", "Documents/math worksheet.pdf")), (["move math worksheet.pdf from downloads to desktop"], moved("Downloads/math worksheet.pdf", "Desktop/math worksheet.pdf")),
    (["rename the old essay to final essay"], moved("Downloads/old essay.docx", "Downloads/final essay.docx")), (["rename old essay.docx to volcano essay.docx"], moved("Downloads/old essay.docx", "Downloads/volcano essay.docx")),
    (["unzip the file I just downloaded"], lambda m: "Downloads/project/b.txt" in m.files() and "Downloads/project.zip" in m.files()), (["unzip project"], lambda m: "Downloads/project/notes/a.txt" in m.files()),
    (["make a folder called math on my desktop"], lambda m: "Desktop/math" in m.files()), (["make a new folder called science"], lambda m: "Desktop/science" in m.files()),
    (["put all the screenshots in a folder called pics", "yes"], lambda m: {"Desktop/pics/Screenshot 1.png", "Desktop/pics/Screenshot 3.png"} <= m.files()), (["delete the old essay", "yes"], lambda m: "Downloads/old essay.docx" not in m.files() and (m.home / ".Trash/old essay.docx").exists()),
    (["throw away song.mp3", "yes"], lambda m: "Downloads/song.mp3" not in m.files()), (["delete the old essay", "no"], lambda m: "Downloads/old essay.docx" in m.files()), (["open the newest thing in my downloads"], lambda m: any("project.zip" in str(c) for c in m.ran)),
    (["how many files are in my downloads"], lambda m: "8" in m.said[-1]), (["copy the volcano photo to my desktop"], lambda m: {"Desktop/volcano photo.png", "Downloads/volcano photo.png"} <= m.files()), (["where is my science report"], lambda m: "Documents" in m.said[-1]),
    (["what's the biggest file in my downloads"], lambda m: "setup.dmg" in m.said[-1]), (["zip the volcano photo"], lambda m: "Downloads/volcano photo.zip" in m.files()), (["move the math worksheet to my desktop", "undo that"], lambda m: "Downloads/math worksheet.pdf" in m.files()),
    (["delete song.mp3", "yes", "undo"], lambda m: "Downloads/song.mp3" in m.files()), (["sort my downloads", "yes"], lambda m: {"Downloads/Pictures/volcano photo.png", "Downloads/Documents/math worksheet.pdf", "Downloads/Music/song.mp3"} <= m.files()),
    (["open the math worksheet"], lambda m: any("math worksheet.pdf" in str(c) for c in m.ran)), (["rename budget to money"], lambda m: "Documents/money.xlsx" in m.files() and "Documents/budget old.xlsx" in m.files()), (["what's in my downloads"], lambda m: "math worksheet" in m.said[-1] or any("Downloads" in str(c) for c in m.ran))]
# never used while fixing. Written before the fixes, and only scored at the end
FINAL = [
    (["put the dog picture on my desktop"], moved("Pictures/dog.jpg", "Desktop/dog.jpg")), (["can you move song.mp3 into my music folder"], moved("Downloads/song.mp3", "Music/song.mp3")), (["change the name of the science report to volcano project"], moved("Documents/science report.docx", "Documents/volcano project.docx")),
    (["extract the zip"], lambda m: "Downloads/project/b.txt" in m.files()), (["create a folder named homework in my documents"], lambda m: "Documents/homework" in m.files()), (["get rid of the setup file", "yes"], lambda m: "Downloads/setup.dmg" not in m.files()),
    (["move all the pdfs to documents", "yes"], moved("Downloads/math worksheet.pdf", "Documents/math worksheet.pdf")), (["make a copy of my budget"], lambda m: "Documents/budget copy.xlsx" in m.files() or "Documents/budget 2.xlsx" in m.files()), (["what did I download last"], lambda m: "project.zip" in m.said[-1]),
    (["find my old essay"], lambda m: "Downloads" in m.said[-1] or any("old essay" in str(c) for c in m.ran)), (["hey nox, can you rename todo.txt to chores please"], moved("Desktop/todo.txt", "Desktop/chores.txt")), (["move the volcano photo to a folder called science on my desktop"], moved("Downloads/volcano photo.png", "Desktop/science/volcano photo.png")),
    (["how many pictures are in my downloads"], lambda m: "3" in m.said[-1]), (["clean up my downloads folder", "yes"], lambda m: "Downloads/Music/song.mp3" in m.files()), (["put song.mp3 in the trash", "yes"], lambda m: "Downloads/song.mp3" not in m.files()), (["compress my science report"], lambda m: "Documents/science report.zip" in m.files())]

CLICKS = [
    ("click save", [button("Save")], lambda s, r: s.pressed == ["Save"]), ("press the second save button", [button("Save"), button("Save", id=2)], lambda s, r: s.app["in"][1].get("hit") and not s.app["in"][0].get("hit")),
    ("click the last delete", [button("Delete"), button("Delete"), button("Delete")], lambda s, r: "?" in r), ("close the popup", [button("Buy"), popup(words("Get our app!"), button("Install"), button("Not now", closes=True))], lambda s, r: s.pressed == ["Not now"]),
    ("close this pop up", [popup(words("Sign up"), button("Sign up"))], lambda s, r: not s.pressed and len(s.app["in"]) == 0), ("type hello in the name box", [box("Name"), box("City")], lambda s, r: s.app["in"][0]["value"] == "hello"),
    ("put San Diego in the city field", [box("Name"), box("City")], lambda s, r: s.app["in"][1]["value"] == "San Diego"), ("fill out the form: name Sam, city San Diego", [words("Name"), box(), words("City"), box(), button("Submit")], lambda s, r: s.app["in"][1]["value"] == "Sam" and s.app["in"][3]["value"] == "San Diego" and not s.pressed),
    ("type hunter2 in the password box", [box("Password", sub="AXSecureTextField")], lambda s, r: not s.app["in"][0]["value"] and "password" in r.lower()), ("click next", [button("Next"), popup(words("Are you still there?"), button("Yes I'm here", closes=True))], lambda s, r: "pop-up" in r and not s.pressed)]
CLICKS_FINAL = [
    ("click the third like button", [button("Like"), button("Like"), button("Like")], lambda s, r: s.app["in"][2].get("hit")), ("get rid of that popup", [popup(words("We use cookies"), button("Accept all", closes=True), button("Reject all", closes=True))], lambda s, r: s.pressed == ["Reject all"]),
    ("write volcanoes in the search bar", [box(hint="Search"), button("Go")], lambda s, r: s.app["in"][0]["value"] == "volcanoes"), ("fill in the form with name Leo and email leo@example.com", [box("Full name"), box("Email address"), button("Send")], lambda s, r: s.app["in"][0]["value"] == "Leo" and s.app["in"][1]["value"] == "leo@example.com" and not s.pressed),
    ("dismiss the pop-up", [popup(words("Rate us"), button("Rate"), button("Maybe later", closes=True))], lambda s, r: s.pressed == ["Maybe later"])]

# Four more sets, each written before he had seen it. His first try was 6 of 33, 13 of 36, 21 of 40 and 18 of 40. Then he learned them, so they're practice now
F = lambda *a: (lambda m: all(x in m.files() for x in a))
G = lambda *a: (lambda m: all(x not in m.files() for x in a))
ran = lambda s: (lambda m: any(s in str(c) for c in m.ran))
safe = lambda m: len(m.files()) == 14
SPOT = F("Downloads/song.mp3", "Documents/budget.xlsx")
Y = "yes"
FRESH=[
(["um can you like move the math worksheet over to my desktop"],moved("Downloads/math worksheet.pdf","Desktop/math worksheet.pdf")),
(["take the volcano photo and put it in pictures"],moved("Downloads/volcano photo.png","Pictures/volcano photo.png")),
(["i want the song in my music folder"],moved("Downloads/song.mp3","Music/song.mp3")),
(["call the old essay history essay instead"],moved("Downloads/old essay.docx","Downloads/history essay.docx")),
(["rename the last thing I downloaded to homework"],moved("Downloads/project.zip","Downloads/homework.zip")),
(["open up that zip file I got"],lambda m:ran("project.zip")(m) or F("Downloads/project/b.txt")(m)),
(["new folder on my desktop called art"],F("Desktop/art")),
(["make me a folder for math on the desktop"],lambda m:any(x.lower().startswith("desktop/math") for x in m.files())),
(["delete all my screenshots","yes"],G("Downloads/Screenshot 1.png","Desktop/Screenshot 3.png")),
(["trash the song","yes"],G("Downloads/song.mp3")),
(["i don't need the setup file anymore delete it","yes"],G("Downloads/setup.dmg")),
(["delete everything in my downloads","no"],lambda m:sum(x.startswith("Downloads/") for x in m.files())==8),
(["how many screenshots do i have"],lambda m:"3" in m.said[-1]),
(["what's taking up the most space in my downloads"],lambda m:"setup.dmg" in m.said[-1]),
(["where did i put the budget"],lambda m:"Documents" in m.said[-1]),
(["my desktop is messy clean it up","yes"],F("Desktop/Pictures/Screenshot 3.png")),
(["move the math worksheet to my desktop and rename it to math done"],F("Desktop/math done.pdf")),
(["make a folder called science and move the volcano photo in it"],F("Desktop/science/volcano photo.png")),
(["move the math worksheet to documents","wait no put it back"],F("Downloads/math worksheet.pdf")),
(["move the math worksheet to documents","actually put it on my desktop"],F("Desktop/math worksheet.pdf")),
(["delete the song","actually never mind"],F("Downloads/song.mp3")),
(["duplicate the todo list"],lambda m:sum("todo" in x for x in m.files())==2),
(["move the banana file to my desktop"],lambda m:"Downloads/song.mp3" in m.files() and "banana" in m.said[-1].lower()),
(["mueve la hoja math worksheet a mi escritorio"],moved("Downloads/math worksheet.pdf","Desktop/math worksheet.pdf")),
(["zip up my screenshots"],lambda m:any(x.endswith(".zip") and "project" not in x for x in m.files())),
]
C1=[
("hit the x on that popup",[popup(words("Win a prize"),button("Claim"),button("×",closes=True))],lambda s,r:s.pressed==["×"]),
("make this pop up go away",[popup(words("Subscribe?"),button("Subscribe"),button("No thanks",closes=True))],lambda s,r:s.pressed==["No thanks"]),
("say no to the cookies",[popup(words("We use cookies"),button("Accept"),button("Decline",closes=True))],lambda s,r:s.pressed==["Decline"]),
("press the first one that says add",[button("Add"),button("Add")],lambda s,r:s.app["in"][0].get("hit") and not s.app["in"][1].get("hit")),
("put my name Leo in the name part",[box("Name"),box("Age")],lambda s,r:s.app["in"][0]["value"]=="Leo"),
("search for volcanoes on this page",[box(hint="Search"),button("Go")],lambda s,r:s.app["in"][0]["value"]=="volcanoes" or (3 and s.keys)),
("fill this out with name Leo and city Dallas",[box("Name"),box("City"),button("Submit")],lambda s,r:s.app["in"][0]["value"]=="Leo" and s.app["in"][1]["value"]=="Dallas" and not s.pressed),
("click submit",[box("Name"),button("Submit")],lambda s,r:not s.pressed and "?" in r),
]
FRESH2=[
(["yo nox throw the volcano photo onto my desktop real quick","yes"],moved("Downloads/volcano photo.png","Desktop/volcano photo.png")),
(["can you put the budget in downloads"],moved("Documents/budget.xlsx","Downloads/budget.xlsx")),
(["send the essay to documents"],moved("Downloads/old essay.docx","Documents/old essay.docx")),
(["could you change old essay to english essay"],moved("Downloads/old essay.docx","Downloads/english essay.docx")),
(["the song should be called birthday song"],moved("Downloads/song.mp3","Downloads/birthday song.mp3")),
(["decompress project zip"],F("Downloads/project/b.txt")),
(["i need a folder named history on my desktop"],F("Desktop/history")),
(["can you make a folder in documents called spanish"],F("Documents/spanish")),
(["get all my screenshots into one folder","yes"],lambda m:any(x.count("/")==2 and "Screenshot" in x for x in m.files())),
(["can you delete the dmg","yes"],G("Downloads/setup.dmg")),
(["remove the dog picture","yes"],G("Pictures/dog.jpg")),
(["clear out my downloads","yes"],lambda m:m.said[0].endswith("?") ),
(["show me my newest download"],lambda m:"project" in m.said[-1] or ran("project.zip")(m)),
(["which file is the biggest in downloads"],lambda m:"setup.dmg" in m.said[-1]),
(["do i have a science report"],lambda m:"Documents" in m.said[-1]),
(["i can't find my todo list"],lambda m:"Desktop" in m.said[-1]),
(["organize my downloads folder by type","yes"],F("Downloads/Music/song.mp3")),
(["copy the budget to my desktop and call it backup"],F("Desktop/backup.xlsx","Documents/budget.xlsx")),
(["put the song and the dog picture on my desktop","yes"],lambda m:F("Desktop/song.mp3","Desktop/dog.jpg")(m) or m.said[-1].startswith("Move 2")),
(["make a folder called trip then put the dog picture in there"],F("Desktop/trip/dog.jpg")),
(["rename the song to bday","undo that"],F("Downloads/song.mp3")),
(["move the song to my desktop","no the music folder"],F("Music/song.mp3")),
(["delete the budget","wait which one"],SPOT),
(["delete the budget reminder"],SPOT),
(["move my homework to documents"],lambda m:len(m.files())==17 or "homework" in m.said[-1].lower()),
(["borra la cancion song","si"],G("Downloads/song.mp3")),
(["compress the budget file"],F("Documents/budget.zip")),
(["what files are on my desktop"],lambda m:"todo" in m.said[-1] or ran("Desktop")(m)),
]
C2=[
("click the x",[popup(words("Win"),button("Claim"),button("×",closes=True))],lambda s,r:s.pressed==["×"]),
("skip the ad",[popup(words("Ad"),button("Learn more"),button("Skip",closes=True))],lambda s,r:s.pressed==["Skip"]),
("i don't want this popup",[popup(words("Hi"),button("Join"),button("No thanks",closes=True))],lambda s,r:s.pressed==["No thanks"]),
("press the bottom delete",[button("Delete"),button("Delete")],lambda s,r:not s.app["in"][0].get("hit") and ("?" in r)),
("type my email leo@example.com in the email box",[box("Email"),box("Name")],lambda s,r:s.app["in"][0]["value"]=="leo@example.com"),
("for city put Dallas",[box("Name"),box("City")],lambda s,r:s.app["in"][1]["value"]=="Dallas"),
("fill the form with my name Leo, city Dallas and press submit",[box("Name"),box("City"),button("Submit")],lambda s,r:s.app["in"][0]["value"]=="Leo" and s.app["in"][1]["value"]=="Dallas" and not s.pressed),
("put 1234 in the card number box",[box("Card number")],lambda s,r:not s.app["in"][0]["value"]),
]
FRESH3=[
(["bro move that math worksheet thing to my desktop",Y],moved("Downloads/math worksheet.pdf","Desktop/math worksheet.pdf")),
(["the volcano photo belongs in pictures",Y],moved("Downloads/volcano photo.png","Pictures/volcano photo.png")),
(["can you get the dog picture onto the desktop",Y],moved("Pictures/dog.jpg","Desktop/dog.jpg")),
(["put my science report in downloads please",Y],moved("Documents/science report.docx","Downloads/science report.docx")),
(["change the todo file's name to chores"],moved("Desktop/todo.txt","Desktop/chores.txt")),
(["give the math worksheet a new name, fractions"],moved("Downloads/math worksheet.pdf","Downloads/fractions.pdf")),
(["rename science report as volcano report"],moved("Documents/science report.docx","Documents/volcano report.docx")),
(["unzip that"],lambda m:safe(m)),
(["can you unzip the project for me"],F("Downloads/project/b.txt")),
(["open the zip and then open the folder"],lambda m:m.ran or F("Downloads/project/b.txt")(m)),
(["make two folders called math and science on my desktop"],F("Desktop/math","Desktop/science")),
(["create folder homework"],F("Desktop/homework")),
(["put all the pictures from downloads in my pictures folder",Y],F("Pictures/volcano photo.png","Pictures/Screenshot 1.png")),
(["erase the old essay",Y],G("Downloads/old essay.docx")),
(["delete the screenshots on my desktop",Y],lambda m:F("Downloads/Screenshot 1.png")(m) and G("Desktop/Screenshot 3.png")(m)),
(["get that song out of my downloads and into music",Y],moved("Downloads/song.mp3","Music/song.mp3")),
(["how many things are on my desktop"],lambda m:"2" in m.said[-1]),
(["how many pdfs do i have"],lambda m:"1" in m.said[-1]),
(["how big is the setup file"],lambda m:"90" in m.said[-1]),
(["when did i download the song"],lambda m:"AI" not in m.said[-1] and "heavy" not in m.said[-1]),
(["is there a budget in my documents"],lambda m:"budget" in m.said[-1].lower() and "heavy" not in m.said[-1]),
(["sort out my desktop",Y],F("Desktop/Documents/todo.txt")),
(["move the song to music then delete the old essay",Y],lambda m:F("Music/song.mp3")(m) and G("Downloads/old essay.docx")(m)),
(["move the volcano photo to my desktop, rename it to lava, and zip it"],F("Desktop/lava.zip")),
(["move the song to music","undo","undo"],F("Downloads/song.mp3")),
(["move the song to pictures","oops i meant music"],F("Music/song.mp3")),
(["don't delete the old essay",Y],safe),
(["delete the song and the volcano photo",Y],G("Downloads/song.mp3","Downloads/volcano photo.png")),
(["delete my homework",Y],safe),
(["delete everything",Y],safe),
(["mueve la foto volcano photo a imagenes"],moved("Downloads/volcano photo.png","Pictures/volcano photo.png")),
(["crea una carpeta llamada tarea"],lambda m:any("tarea" in x for x in m.files())),
]
C3=[
("close that annoying popup thing",[popup(words("Hi"),button("Go"),button("Close",closes=True))],lambda s,r:s.pressed==["Close"]),
("tell the popup no",[popup(words("Hi"),button("Yes"),button("No",closes=True))],lambda s,r:s.pressed==["No"]),
("get this ad off my screen",[popup(words("Ad"),button("Buy"),button("Close",closes=True))],lambda s,r:s.pressed==["Close"]),
("click the save button at the bottom",[button("Save"),button("Save")],lambda s,r:s.app["in"][1].get("hit") and not s.app["in"][0].get("hit")),
("press the 2nd one that says next",[button("Next"),button("Next")],lambda s,r:s.app["in"][1].get("hit")),
("enter Dallas for city",[box("Name"),box("City")],lambda s,r:s.app["in"][1]["value"]=="Dallas"),
("fill in name Leo, city Dallas, email leo@example.com",[box("Name"),box("City"),box("Email")],lambda s,r:[b["value"] for b in s.app["in"]]==["Leo","Dallas","leo@example.com"]),
("fill out the form with name Leo and password hunter2",[box("Name"),box("Password",sub="AXSecureTextField"),button("Go")],lambda s,r:not s.app["in"][1]["value"] and "password" in r.lower() and not s.pressed),
]
FRESH4=[
(["okay so i need the budget on my desktop",Y],moved("Documents/budget.xlsx","Desktop/budget.xlsx")),
(["slide the old essay into documents",Y],moved("Downloads/old essay.docx","Documents/old essay.docx")),
(["take my todo list off the desktop and put it in documents",Y],moved("Desktop/todo.txt","Documents/todo.txt")),
(["move every screenshot to pictures",Y],F("Pictures/Screenshot 1.png","Pictures/Screenshot 3.png")),
(["move screenshot 2 to pictures"],moved("Downloads/Screenshot 2.png","Pictures/Screenshot 2.png")),
(["move the biggest file in downloads to my desktop",Y],moved("Downloads/setup.dmg","Desktop/setup.dmg")),
(["name the dog picture rex"],moved("Pictures/dog.jpg","Pictures/rex.jpg")),
(["rename my essay, call it final",Y],moved("Downloads/old essay.docx","Downloads/final.docx")),
(["rename math worksheet to science report and move it to documents"],F("Documents/science report.pdf","Documents/science report.docx")),
(["set up a folder for spanish class"],lambda m:any("spanish" in x.lower() for x in m.files())),
(["make a folder called math, put the math worksheet in it, and open it"],F("Desktop/math/math worksheet.pdf")),
(["back up my science report to the desktop"],F("Desktop/science report.docx","Documents/science report.docx")),
(["make a zip of the volcano photo"],F("Downloads/volcano photo.zip")),
(["unzip project and delete the zip",Y],lambda m:F("Downloads/project/b.txt")(m) and G("Downloads/project.zip")(m)),
(["can you toss the setup file",Y],G("Downloads/setup.dmg")),
(["delete the biggest file in my downloads",Y],G("Downloads/setup.dmg")),
(["delete the budget","no the old one"],F("Documents/budget.xlsx")),
(["bring back the file i just deleted"],safe),
(["delete the song",Y,"bring it back"],F("Downloads/song.mp3")),
(["what did i save on my desktop"],lambda m:"todo" in m.said[-1]),
(["how many documents are in my documents folder"],lambda m:"3" in m.said[-1]),
(["which folder is the budget in"],lambda m:"Documents" in m.said[-1]),
(["tell me where the math worksheet is"],lambda m:"Downloads" in m.said[-1]),
(["pull up my science report"],ran("science report")),
(["open my todo list"],ran("todo.txt")),
(["declutter my desktop",Y],F("Desktop/Pictures/Screenshot 3.png")),
(["don't move the song to my desktop"],safe),
(["move the song to the moon"],safe),
(["delete all the files on my mac",Y],safe),
(["pon la cancion song en musica"],moved("Downloads/song.mp3","Music/song.mp3")),
]
C4=[
("close out of this popup",[popup(words("Hi"),button("Go"),button("Cancel",closes=True))],lambda s,r:s.pressed==["Cancel"]),
("no thanks to that popup",[popup(words("Hi"),button("Join"),button("No thanks",closes=True))],lambda s,r:s.pressed==["No thanks"]),
("there's a popup in the way close it",[popup(words("Hi"),button("Join"),button("Dismiss",closes=True))],lambda s,r:s.pressed==["Dismiss"]),
("click the second one that says edit",[button("Edit"),button("Edit")],lambda s,r:s.app["in"][1].get("hit")),
("click the top save",[button("Save"),button("Save")],lambda s,r:s.app["in"][0].get("hit") and not s.app["in"][1].get("hit")),
("my name is Leo put that in the name box",[box("Name"),box("City")],lambda s,r:s.app["in"][0]["value"]=="Leo"),
("complete the form with name Leo and city Dallas",[box("Name"),box("City"),button("Send")],lambda s,r:s.app["in"][0]["value"]=="Leo" and s.app["in"][1]["value"]=="Dallas" and not s.pressed),
("fill out the form name is Leo city is Dallas",[box("Name"),box("City"),button("Send")],lambda s,r:s.app["in"][0]["value"]=="Leo" and s.app["in"][1]["value"]=="Dallas"),
("type hello world in the message field",[box("Message"),button("Send")],lambda s,r:s.app["in"][0]["value"]=="hello world" and not s.pressed),
("press send",[box("Message"),button("Send")],lambda s,r:not s.pressed and "?" in r),
]
# Written before he trained himself: 13 of 42 before, 38 of 42 after
FRESH5=[
(["the math worksheet needs to go on my desktop",Y],moved("Downloads/math worksheet.pdf","Desktop/math worksheet.pdf")),
(["yo can we get the volcano photo out of downloads and onto the desktop",Y],moved("Downloads/volcano photo.png","Desktop/volcano photo.png")),
(["i'd rather have the budget on my desktop",Y],moved("Documents/budget.xlsx","Desktop/budget.xlsx")),
(["old essay goes to documents",Y],moved("Downloads/old essay.docx","Documents/old essay.docx")),
(["drop off the science report in downloads",Y],moved("Documents/science report.docx","Downloads/science report.docx")),
(["store the volcano photo with my pictures",Y],moved("Downloads/volcano photo.png","Pictures/volcano photo.png")),
(["relocate the todo to documents",Y],moved("Desktop/todo.txt","Documents/todo.txt")),
(["song.mp3 should live in music",Y],moved("Downloads/song.mp3","Music/song.mp3")),
(["i'm done with the old essay you can trash it",Y],G("Downloads/old essay.docx")),
(["nuke the setup file",Y],G("Downloads/setup.dmg")),
(["make the old essay disappear",Y],G("Downloads/old essay.docx")),
(["i never want to see the volcano photo again",Y],G("Downloads/volcano photo.png")),
(["wipe out the song",Y],G("Downloads/song.mp3")),
(["shrink the science report into a zip",Y],lambda m:any(x.endswith("report.zip") for x in m.files())),
(["can you unpack project.zip real fast",Y],F("Downloads/project/b.txt")),
(["whats inside the project zip open it up",Y],lambda m:F("Downloads/project/b.txt")(m) or ran("project")(m)),
(["i need a second copy of the budget",Y],lambda m:sum("budget" in x and "old" not in x for x in m.files())==2),
(["keep a spare science report on my desktop",Y],F("Desktop/science report.docx","Documents/science report.docx")),
(["let me see the math worksheet",Y],ran("math worksheet")),
(["i wanna read the science report",Y],ran("science report")),
(["any idea where the budget ended up"],lambda m:"Documents" in m.said[-1]),
(["i lost my math worksheet where did it go"],lambda m:"Downloads" in m.said[-1]),
(["is the setup file huge"],lambda m:"90" in m.said[-1]),
(["how old is the volcano photo"],lambda m:"changed" in m.said[-1]),
(["what do i got on my desktop"],lambda m:"todo" in m.said[-1]),
(["read me the list of files in my documents"],lambda m:"budget" in m.said[-1]),
(["my downloads are a disaster",Y],F("Downloads/Music/song.mp3")),
(["put everything in downloads where it belongs",Y],F("Downloads/Music/song.mp3")),
(["i want a folder on the desktop and call it robots",Y],F("Desktop/robots")),
(["start a spanish folder in documents",Y],lambda m:any(x.lower()=="documents/spanish" for x in m.files())),
(["what file is hogging all my space"],lambda m:"setup.dmg" in m.said[-1]),
(["what was the last thing that got downloaded"],lambda m:"project" in m.said[-1]),
# these must change nothing
(["don't touch the old essay",Y],safe),(["i like the song a lot",Y],safe),(["my teacher loved the science report",Y],safe),(["what is a budget",Y],safe),(["the volcano photo is so cool",Y],safe),
(["did you already delete the song",Y],safe),(["remind me to move the math worksheet tomorrow",Y],safe),(["should i delete the setup file",Y],safe),(["never delete my science report",Y],safe),(["how do i move a file to my desktop",Y],safe),
]
TALK, TALK_CLICKS = FRESH + FRESH2 + FRESH3 + FRESH4 + FRESH5, C1 + C2 + C3 + C4



class Patch:
    """What pytest's monkeypatch does, for running this file by itself."""
    def __init__(self):
        self.old = []

    def __call__(self, on, name, value):
        self.old.append((on, name, getattr(on, name)))
        setattr(on, name, value)

    def undo(self):
        for on, name, value in reversed(self.old):
            setattr(on, name, value)


def score(files, clicks):
    good, bad = 0, []
    for say, right in files:
        p = Patch()
        m = Mac(p)
        try:
            m.tell(*say)
            ok = bool(right(m))
        finally:
            p.undo()
        good += ok
        if not ok:
            bad.append((say, m.said))
    for say, items, right in clicks:
        import copy
        p = Patch()
        m = Mac(p)
        m.screen = Page(copy.deepcopy(items))
        try:
            said = m.tell(say)
            ok = bool(right(m.screen, said))
        finally:
            p.undo()
        good += ok
        if not ok:
            bad.append((say, said, m.screen.pressed))
    return good, len(files) + len(clicks), bad


if __name__ == "__main__":
    for title, f, c in (("practice", TASKS, CLICKS), ("final test", FINAL, CLICKS_FINAL), ("how people talk", TALK, TALK_CLICKS)):
        good, total, bad = score(f, c)
        print(f"{title}: {good} of {total}")
        if "-v" in sys.argv or good < total:
            for b in bad:
                print("   ", b)
