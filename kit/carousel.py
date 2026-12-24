import json, math, cairocffi as cairo
# reuse the reel kit (palette, text, shapes, props) at carousel size
src = open("kit_head.py").read().replace("W, H, FPS = 1080, 1920, 30", "W, H, FPS = 1080, 1350, 30")
exec(src); exec(open("kit_props.py").read())
SL = [
 ("cover", None),
 ("1", ("Sign-in logs", "Society ka register", "Raat 3 baje, anjaan desh se login?", "Entra admin center  >  Sign-in logs",
        ["Anjaan desh ya ajeeb time", "1 ghante mein 2 desh se login", "Bahut fail, phir ek success"])),
 ("2", ("Forwarding rules", "Chitthiyan kisi aur pate pe", "Mail chupke se bahar ja raha hai?", "Exchange admin center  >  Mailboxes",
        ["External forwarding ON hai", "Inbox rule: mail move ya delete", "Rule jo aapne nahi banaya"])),
 ("3", ("App consents", "Duplicate chaabi", "Password badla, phir bhi app ke paas access?", "Entra admin center  >  Enterprise apps",
        ["Anjaan app ke paas Mail.Read", "Sirf ek user ne consent diya", "offline_access mila hua hai"])),
 ("4", ("Admin roles", "Master key kiske paas?", "Global Admin list mein naya naam?", "Entra admin center  >  Roles & admins",
        ["Naya Global Admin dikha", "Service account admin bana hai", "Admin bina MFA ke"])),
 ("5", ("MFA methods", "OTP kisi aur ke phone pe", "Naya phone ya app register hua?", "User  >  Authentication methods",
        ["Phone jo aap nahi pehchante", "Naya authenticator app", "Ajeeb location se register"])),
 ("cta", None)]

def slide(i, kind, d):
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s)
    c.set_source_surface(BG); c.paint()
    text(c, "@innovatict_technologies", 540, 1300, 26, "blue", "SemiBold")
    text(c, f"{i + 1}/{len(SL)}", 990, 70, 28, "ink", "SemiBold", "r")
    if kind == "cover":
        text(c, "Koi already", 90, 250, 120, "ink", "ExtraBold", "l")
        text(c, "andar hai?", 90, 390, 120, "red", "ExtraBold", "l")
        pill(c, "5 checks  ·  15 minute", 340, 520, 46, "yel")
        text(c, "Microsoft 365 tenant", 90, 640, 46, "ink", "Bold", "l")
        text(c, "ki security jaanch", 90, 700, 46, "ink", "Bold", "l")
        rrect(c, 200, 800, 680, 360, 30); shape(c, "white", 6)
        person(c, 420, 1150, 0.62, shirt="ink", mask=True, mood="smirk", face=-1)
        laptop(c, 720, 1130, 0.62, ["admin center", "Users: 250"])
        pill(c, "Swipe  >", 540, 1225, 40, "red", "white")
    elif kind == "cta":
        text(c, "Pandrah minute.", 540, 260, 96, "ink")
        text(c, "Paanch checks.", 540, 380, 96, "red")
        for k, n in enumerate(["Sign-in logs", "Forwarding rules", "App consents", "Admin roles", "MFA methods"]):
            y = 520 + k * 100; rrect(c, 220, y - 38, 640, 76, 18); shape(c, "white", 5)
            text(c, n, 270, y + 2, 40, "ink", "Bold", "l"); tick(c, 810, y, 0.7)
        pill(c, "Save karo  ·  IT team ko share karo", 540, 1080, 38, "yel")
        rrect(c, 330, 1150, 420, 96, 48); shape(c, "red", 6); text(c, "Follow", 540, 1198, 46, "white")
    else:
        title, analogy, q, where, flags = d
        c.arc(140, 170, 70, 0, 2 * math.pi); shape(c, "red", 6); text(c, kind, 140, 172, 80, "white")
        text(c, title, 240, 172, 76, "ink", "ExtraBold", "l")
        pill(c, analogy, 540, 320, 44, "yel")
        text(c, q, 540, 440, 42, "ink", "Bold")
        rrect(c, 90, 520, 900, 120, 24); shape(c, "blue", 6)
        text(c, "KAHAN DEKHO", 130, 555, 26, "yel", "ExtraBold", "l")
        text(c, where, 130, 605, 36, "white", "Bold", "l")
        text(c, "RED FLAGS", 90, 720, 36, "red", "ExtraBold", "l")
        for k, f in enumerate(flags):
            y = 810 + k * 120; rrect(c, 90, y - 46, 900, 92, 20); shape(c, "white", 5)
            cross(c, 150, y, 0.7); text(c, f, 210, y + 2, 40, "ink", "Bold", "l")
        text(c, "Ek bhi dikha? Turant investigate karo.", 540, 1200, 34, "blue", "Bold")
    s.write_to_png(f"carousel_{i + 1:02d}.png")

for i, (k, d) in enumerate(SL): slide(i, k, d)
print("ok")
