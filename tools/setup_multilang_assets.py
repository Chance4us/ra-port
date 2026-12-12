#!/usr/bin/env python3
import os, re, textwrap

MP = {"é":"\x82","É":"\x90","à":"\x85","è":"\x8a","ê":"\x88","â":"\x83","ô":"\x93","î":"\x8c","ï":"\x8b","û":"\x96","ù":"\x97","ç":"\x87","Ç":"\x80","ë":"\x89","ü":"\x81"}
enc = lambda s: "".join(MP.get(c, c) for c in s)

BRIEFINGS_FR = {
    "SCG01EA.INI": "Einstein a été capturé par les Soviétiques et est retenu dans un avant-poste au nord-ouest. Sauvez-le avant qu'il ne soit transféré en Russie.@@Infiltrez la base avec Tanya, détruisez le centre de transmissions pour empêcher les renforts ennemis d'intervenir et escortez Einstein jusqu'au point d'évacuation.",
    "SCG02EA.INI": "Einstein est désormais en sécurité, mais le passage vers l'ouest est bloqué par une base soviétique fortifiée.@@Établissez un avant-poste, protégez le convoi allié qui traverse la région et éliminez toutes les forces soviétiques.",
    "SCG03EA.INI": "Les ponts principaux vers le nord ont été détruits par les forces de Staline. Tanya doit infiltrer la vallée enneigée et neutraliser tous les ponts stratégiques ennemis pour couper leur ravitaillement.@@Gardez Tanya en vie.",
    "SCG03EB.INI": "Les ponts principaux vers le nord ont été détruits par les forces de Staline. Tanya doit infiltrer la vallée enneigée et neutraliser tous les ponts stratégiques ennemis pour couper leur ravitaillement.@@Gardez Tanya en vie.",
    "SCG04EA.INI": "Un col montagneux stratégique contrôle l'accès vers l'Allemagne. Les Soviétiques y ont installé des défenses avancées et des lance-fusées V2.@@Construisez votre base, repoussez les assauts ennemis et éliminez toutes les forces soviétiques.",
    "SCG05EA.INI": "Tanya a été capturée et est détenue dans une prison soviétique fortement gardée. Infiltrez le complexe avec un espion pour désactiver les défenses et libérer Tanya.@@Une fois Tanya libérée, détruisez la base ennemie.",
    "SCG05EB.INI": "Tanya a été capturée et est détenue dans une prison soviétique fortement gardée. Infiltrez le complexe avec un espion pour désactiver les défenses et libérer Tanya.@@Une fois Tanya libérée, détruisez la base ennemie.",
    "SCG05EC.INI": "Tanya a été capturée et est détenue dans une prison soviétique fortement gardée. Infiltrez le complexe avec un espion pour désactiver les défenses et libérer Tanya.@@Une fois Tanya libérée, détruisez la base ennemie.",
    "SCG06EA.INI": "Les Soviétiques développent une nouvelle arme secrète dans un complexe côtier. Infiltrez leur centre de recherche avec un espion afin de récupérer les plans du Rideau de Fer.@@Détruisez ensuite les installations navales ennemies.",
    "SCG06EB.INI": "Les Soviétiques développent une nouvelle arme secrète dans un complexe côtier. Infiltrez leur centre de recherche avec un espion afin de récupérer les plans du Rideau de Fer.@@Détruisez ensuite les installations navales ennemies.",
    "SCG07EA.INI": "La flotte soviétique bloque la voie maritime du nord. Déployez vos destroyers et canonnières pour reprendre le contrôle des eaux et éliminer tous les sous-marins et chantiers navals ennemis.",
    "SCG08EA.INI": "La Chronosphère d'Einstein est en cours de test dans ce laboratoire isolé. Les forces soviétiques lancent une offensive massive pour la capturer.@@Défendez la Chronosphère et les centrales électriques jusqu'à la fin des essais.",
    "SCG08EB.INI": "La Chronosphère d'Einstein est en cours de test dans ce laboratoire isolé. Les forces soviétiques lancent une offensive massive pour la capturer.@@Défendez la Chronosphère et les centrales électriques jusqu'à la fin des essais.",
    "SCG09EA.INI": "Un officier soviétique souhaite faire défection et nous remettre des documents cruciaux sur le programme nucléaire de Staline.@@Infiltrez la base ennemie, escortez le transfuge en sécurité et neutralisez la garnison.",
    "SCG09EB.INI": "Un officier soviétique souhaite faire défection et nous remettre des documents cruciaux sur le programme nucléaire de Staline.@@Infiltrez la base ennemie, escortez le transfuge en sécurité et neutralisez la garnison.",
    "SCG10EA.INI": "Les Soviétiques préparent un lancement de missiles nucléaires depuis un complexe souterrain. Infiltrez la base, accédez aux consoles de contrôle et désamorcez les ogives avant la fin du compte à rebours.",
    "SCG10EB.INI": "Les Soviétiques préparent un lancement de missiles nucléaires depuis un complexe souterrain. Infiltrez la base, accédez aux consoles de contrôle et désamorcez les ogives avant la fin du compte à rebours.",
    "SCG11EA.INI": "La marine alliée doit percer le blocus soviétique pour ouvrir la route vers Moscou. Utilisez vos croiseurs pour bombarder les défenses côtières et débarquez vos troupes afin d'anéantir la base ennemie.",
    "SCG11EB.INI": "La marine alliée doit percer le blocus soviétique pour ouvrir la route vers Moscou. Utilisez vos croiseurs pour bombarder les défenses côtières et débarquez vos troupes afin d'anéantir la base ennemie.",
    "SCG12EA.INI": "Nous approchons du coeur du territoire soviétique. Détruisez le centre technologique ennemi et neutralisez le Rideau de Fer pour ouvrir la voie à l'assaut final contre Moscou.",
    "SCG13EA.INI": "Des générateurs de brouillage et des bobines Tesla protègent l'accès principal à la capitale. Infiltrez le réseau énergétique soviétique, coupez l'alimentation des défenses et éliminez toutes les forces ennemies.",
    "SCG14EA.INI": "L'assaut final sur Moscou commence. Mobilisez toutes les forces alliées disponibles, percez les dernières lignes de défense de Staline et détruisez le quartier général soviétique pour mettre fin à la guerre.",
    "SCU01EA.INI": "Un village frontalier abrite des résistants alliés qui harcèlent nos lignes de ravitaillement. Le camarade Staline exige une démonstration de force immédiate.@@Rasez le village et éliminez toute présence alliée.",
    "SCU02EA.INI": "Notre avant-poste est encerclé par des forces alliées. Prenez le commandement de la garnison, repoussez leurs attaques et détruisez leur base principale dans le secteur.",
    "SCU02EB.INI": "Notre avant-poste est encerclé par des forces alliées. Prenez le commandement de la garnison, repoussez leurs attaques et détruisez leur base principale dans le secteur.",
    "SCU03EA.INI": "Un espion allié a dérobé des plans secrets et tente de fuir vers le sud. Traquez-le avec vos chiens d'attaque et vos troupes avant qu'il ne rejoigne la frontière alliée.",
    "SCU04EA.INI": "Les Alliés tentent de couper notre axe de ravitaillement principal. Déployez vos chars lourds, sécurisez la route et détruisez l'ensemble des installations alliées de la région.",
    "SCU04EB.INI": "Les Alliés tentent de couper notre axe de ravitaillement principal. Déployez vos chars lourds, sécurisez la route et détruisez l'ensemble des installations alliées de la région.",
    "SCU05EA.INI": "Une île stratégique contrôle le détroit. Construisez un chantier naval, déployez vos sous-marins et débarquez des troupes pour conquérir la base insulaire alliée.",
    "SCU06EA.INI": "Un convoi transportant des composants essentiels pour le Rideau de Fer doit traverser un territoire contesté. Escortez les camions jusqu'à leur destination et détruisez la base ennemie.",
    "SCU06EB.INI": "Un convoi transportant des composants essentiels pour le Rideau de Fer doit traverser un territoire contesté. Escortez les camions jusqu'à leur destination et détruisez la base ennemie.",
    "SCU07EA.INI": "Le complexe nucléaire de Korengrad subit une avarie critique. Envoyez vos ingénieurs réparer les réacteurs avant l'explosion tout en repoussant les saboteurs alliés.",
    "SCU08EA.INI": "Un général soviétique traître a rejoint les Alliés avec une division blindée. Écrasez sa rébellion et détruisez la base alliée qui le protège.",
    "SCU08EB.INI": "Un général soviétique traître a rejoint les Alliés avec une division blindée. Écrasez sa rébellion et détruisez la base alliée qui le protège.",
    "SCU09EA.INI": "Un camion transportant le prototype de la Chronosphère alliée tente de quitter le secteur. Interceptez le convoi, capturez le camion et éliminez l'escorte ennemie.",
    "SCU10EA.INI": "La Chronosphère alliée est sur le point d'être évacuée par voie ferroviaire. Neutralisez les défenses du complexe et capturez le centre de recherche avant que la technologie ne nous échappe.",
    "SCU11EA.INI": "La flotte alliée protège l'accès aux îles britanniques. Utilisez vos sous-marins, croiseurs lance-missiles et bombardiers MIG pour couler tous les navires et détruire les ports ennemis.",
    "SCU11EB.INI": "La flotte alliée protège l'accès aux îles britanniques. Utilisez vos sous-marins, croiseurs lance-missiles et bombardiers MIG pour couler tous les navires et détruire les ports ennemis.",
    "SCU12EA.INI": "Les Alliés tentent de stabiliser la Chronosphère dans un bastion fortifié. Lancez une offensive totale et capturez leur centre de commandement.",
    "SCU13EA.INI": "Capturer la Chronosphère intacte est notre priorité absolue. Percez le périmètre défensif allié et prenez le contrôle de l'installation sans la détruire.",
    "SCU14EA.INI": "Londres est le dernier bastion de la résistance alliée en Europe. Déployez toute la puissance de l'Armée Rouge et écrasez définitivement les forces alliées.",
    "SCG20EA.INI": "Un convoi soviétique transportant du fluide hydraulique pour cyborgs doit faire le plein à proximité. Cet arrêt est l'occasion idéale de perturber la production ennemie.@@Détruisez le convoi et la base sans qu'aucun camion ne s'échappe. Infiltrez le radar soviétique avec un espion pour localiser l'itinéraire du convoi.",
    "SCG21EA.INI": "L'itinéraire du convoi mène directement à cette installation souterraine. Progressez à travers les tunnels, éliminez toute résistance et atteignez la sortie arrière du complexe.",
    "SCG22EA.INI": "L'entrée principale de l'usine est protégée par un mur de bobines Tesla. Infiltrez le secteur énergétique à l'est, détruisez les centrales électriques puis rasez la base soviétique.",
    "SCG23EA.INI": "Des scientifiques alliés sont retenus en otage dans un laboratoire chimique soviétique. Libérez tous les chercheurs et détruisez les installations ennemies.",
    "SCG24EA.INI": "Les Soviétiques ont déployé des chars Mammouth expérimentaux dans cette vallée. Repoussez leur assaut blindé et détruisez leur usine d'armement.",
    "SCG26EA.INI": "Un avant-poste allié isolé est coupé de tout ravitaillement. Tenez votre position face aux vagues d'attaque soviétiques jusqu'à l'arrivée des renforts.",
    "SCG27EA.INI": "Les Soviétiques utilisent un brouilleur radar longue portée pour masquer leurs mouvements de troupes. Détruisez les installations radar et neutralisez la garnison ennemie.",
    "SCG28EA.INI": "Une base soviétique fortifiée protège une rampe de lancement de missiles V2. Percez leurs défenses et détruisez tous les silos et bâtiments ennemis.",
    "SCU31EA.INI": "Un avant-poste allié observe nos mouvements de troupes à la frontière. Lancez une attaque éclair et éliminez toutes les forces alliées du secteur.",
    "SCU32EA.INI": "Des espions alliés tentent de saboter notre réseau ferroviaire. Protégez les trains de ravitaillement et détruisez la base ennemie cachée dans les collines.",
    "SCU33EA.INI": "Les Alliés ont fortifié un passage fluvial stratégique. Déployez vos chars lourds et votre artillerie pour écraser leurs défenses.",
    "SCU34EA.INI": "Un centre de recherche allié teste de nouveaux brouilleurs radar. Infiltrez le périmètre et détruisez toutes les installations scientifiques ennemies.",
    "SCU35EA.INI": "Le général Stavros dirige personnellement la défense de ce secteur. Brisez ses lignes fortifiées et anéantissez son quartier général.",
    "SCU36EA.INI": "Nos sous-marins ont repéré une flotte de transport alliée. Coulez tous les navires ennemis et détruisez leurs chantiers navals.",
    "SCU37EA.INI": "Une attaque surprise alliée menace nos silos nucléaires. Défendez les silos à tout prix et lancez une contre-offensive.",
    "SCU38EA.INI": "La dernière poche de résistance alliée de la région s'est retranchée dans cette forteresse. Éliminez toutes les unités et structures ennemies.",
    "SCG40EA.INI": "Les Soviétiques ont développé un nouveau char Tesla redoutable. Infiltrez leur terrain d'essai, détruisez les prototypes et rasez le centre de recherche.",
    "SCG41EA.INI": "Un convoi médical allié est pris au piège derrière les lignes ennemies. Ouvrez un corridor sécurisé et escortez les véhicules jusqu'à notre base.",
    "SCG42EA.INI": "Une flotte de sous-marins lance-missiles soviétiques menace nos côtes. Repérez et détruisez tous les sous-marins et ports ennemis.",
    "SCG43EA.INI": "La Chronosphère a subi une surcharge critique et téléporte des unités de façon imprévisible. Stabilisez le secteur et éliminez les forces soviétiques.",
    "SCG44EA.INI": "Un complexe souterrain soviétique produit des troupes de choc équipées d'armes Tesla. Neutralisez les générateurs et nettoyez l'installation.",
    "SCG45EA.INI": "Les Alliés doivent reprendre le contrôle d'un noeud ferroviaire stratégique. Détruisez la garnison soviétique et sécurisez la gare.",
    "SCG46EA.INI": "Tanya mène un commando derrière les lignes soviétiques pour saboter un dépôt de carburant majeur. Détruisez tous les réservoirs et évacuez l'équipe.",
    "SCG47EA.INI": "Une offensive blindée soviétique fonce vers notre quartier général. Organisez la défense, détruisez leurs chars et contre-attaquez.",
    "SCG48EA.INI": "Le dernier complexe expérimental de Staline est protégé par le Rideau de Fer. Percez leurs défenses et détruisez toutes les installations soviétiques.",
    "SCU40EA.INI": "Nos nouveaux chars Tesla sont prêts au combat. Testez leur puissance de feu contre la base alliée voisine et rasez toutes leurs structures.",
    "SCU41EA.INI": "Les Alliés ont déployé des hélicoptères Longbow pour harceler nos colonnes blindées. Établissez une défense antiaérienne et détruisez leurs héliports.",
    "SCU42EA.INI": "Un avant-poste soviétique isolé doit résister à un siège allié. Tenez bon jusqu'à l'arrivée des renforts de l'Armée Rouge.",
    "SCU43EA.INI": "Des ingénieurs alliés tentent de réparer un pont stratégique. Empêchez la reconstruction et détruisez leur base d'opérations.",
    "SCU44EA.INI": "Nos troupes de choc Tesla doivent infiltrer un complexe allié fortifié. Coupez leur alimentation électrique et éliminez toute résistance.",
    "SCU45EA.INI": "Un convoi nucléaire soviétique traverse une zone montagneuse. Protégez les camions contre les embuscades alliées jusqu'au point de livraison.",
    "SCU46EA.INI": "Les Alliés préparent un débarquement amphibie massif. Repoussez leurs barges de débarquement et détruisez leurs ports.",
    "SCU47EA.INI": "Un centre de commandement allié coordonne les attaques aériennes dans la région. Détruisez le quartier général et toutes les forces ennemies.",
    "SCU48EA.INI": "L'offensive finale soviétique balaye les dernières défenses alliées. Anéantissez toutes les unités et structures ennemies sur la carte.",
    "SCA01EA.INI": "Des signaux étranges proviennent d'un avant-poste isolé qui ne répond plus. Envoyez une équipe de reconnaissance enquêter sur place et sécuriser le périmètre.",
    "SCA02EA.INI": "Des créatures géantes surgissent des galeries souterraines et attaquent nos installations. Évacuez les civils et éliminez toutes les menaces dans le secteur.",
    "SCA03EA.INI": "Nous avons localisé les nids principaux à la surface. Détruisez tous les accès aux tunnels et nettoyez la région.",
    "SCA04EA.INI": "Descendez dans les galeries souterraines et éliminez la reine pour mettre définitivement fin à cette invasion."
}

def build_fr_dict():
    cpp = open("CODE/NETDLG.CPP", "rb").read()
    pos = cpp.index(b"char const *FreMisStr[]")
    items = re.findall(rb'"([^"]*)"', cpp[pos:])
    return {items[i].decode("cp437"): items[i+1].decode("cp437") for i in range(0, len(items)-1, 2)}

def main():
    fr_dict = build_fr_dict()
    fre_lines = []
    for sec, txt in BRIEFINGS_FR.items():
        fre_lines.append(f"[{sec}]")
        fre_lines += [f"{i}={l}" for i, l in enumerate(textwrap.wrap(enc(txt), 75, break_long_words=False), 1)] + [""]
    fre_bytes = ("\r\n".join(fre_lines) + "\r\n").encode("latin-1")

    for d in ["build-linux/assets/redalert/allies", "build-linux/assets/redalert/soviet"]:
        if not os.path.isdir(d):
            continue
        open(os.path.join(d, "MISSION.FRE"), "wb").write(fre_bytes)
        entries = []
        for pkt in ("MISSIONS.PKT", "CSTRIKE.PKT", "AFTMATH.PKT"):
            p = os.path.join(d, pkt)
            if os.path.isfile(p):
                for line in open(p, "rb").read().decode("cp437").split("\n"):
                    line = line.strip()
                    if "=" in line and not line.startswith("["):
                        k, v = line.split("=", 1)
                        entries.append((k, v))
        if entries:
            base_out = "[Missions]\r\n" + "\r\n".join(f"{k}={v}" for k, v in entries) + "\r\n"
            fr_out = "[Missions]\r\n" + "\r\n".join(f"{k}={fr_dict.get(v, v)}" for k, v in entries) + "\r\n"
            open(os.path.join(d, "BASE_MISSIONS.PKT"), "wb").write(base_out.encode("cp437"))
            open(os.path.join(d, "MISSIONS_FR.PKT"), "wb").write(fr_out.encode("cp437"))
        print(f"OK: {d} (MISSION.FRE + PKT-Dateien aktualisiert)")

if __name__ == "__main__":
    main()
