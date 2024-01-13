import sys
from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QLineEdit, QVBoxLayout,
    QPushButton, QHBoxLayout, QMessageBox, QSizePolicy)
from PyQt5.QtGui import QPixmap
from PyQt5.QtCore import Qt
import re

#definir une classe de resistance 
class Resistance:
    def __init__(self, val):
        self.val = val

#definir une classe pour les combinaisons possibles des resistances
class ResistanceCombo:
    def __init__(self, resists):
        self.resists = resists

    def target_exist(self, resist):
        return resist

    def series(self, resist1, resist2):
        return resist1 + resist2

    def parallel(self, resist1, resist2):
        return (resist1 * resist2) / (resist1 + resist2)
    
    # fonction qui trouve la combinaison optimale
    def find_best_combination(self, target):
        best_association = ""
        best_val = float('inf')

        for r1 in self.resists:
            for r2 in self.resists:
                
                # case0 est le cas ou la resistance existe deja dans E6
                case0 = self.target_exist(target)
                if target == r2.val:           
                    return "valeur existe", case0

                case1 = self.series(r1.val, r2.val)
                if abs(target - case1) < abs(target - best_val):
                    best_association = f"{r1.val} + {r2.val}"
                    best_val = case1

                case2 = self.parallel(r1.val, r1.val)
                if abs(target - case2) < abs(target - best_val):
                    best_association = f"{r1.val} // {r1.val}"
                    best_val = case2

                case3 = self.series(r1.val, self.parallel(r2.val, r2.val))
                if abs(target - case3) < abs(target - best_val):
                    best_association = f"{r1.val} + ({r2.val} // {r2.val})"
                    best_val = case3

                case4 = self.series(self.parallel(r1.val, r1.val), self.parallel(r2.val, r2.val))
                if abs(target - case4) < abs(target - best_val):
                    best_association = f"({r1.val} // {r1.val}) + ({r2.val} // {r2.val})"
                    best_val = case4

        return best_association, best_val

class AppInterface(QWidget):
    def __init__(self):
        super().__init__()

        self.init_ui()

    def calcule(self):
        
        # ici on check si la valeure entree est valide
        try:
            target = float(self.input.text())
            print(f"La valeur {target} est un float.")
        except ValueError:
            print(f"La valeur {self.input.text()} n'est pas un float valide.")
            self.afficheMessage2()

        resistances_val = [1000, 1500, 2200, 3300, 4700, 6800]
        resists = [Resistance(val) for val in resistances_val]

        network = ResistanceCombo(resists)
        best_association, best_val = network.find_best_combination(target)

        result_text1 = f"<b>{best_association} \n </b>"
        self.resultat1.setText(result_text1)

        result_text2 = f"<b> {best_val} ohms</b>"
        self.resultat2.setText(result_text2)

        if "valeur existe" in best_association:
            self.afficheMessage1()

        self.schema(best_association)
        
        
    # ici une extra feature pour dessiner le schema du combinaison 
    #schema parallel
    def schema_case1(self, resist_vals):
        schema_lines = "<br>".join([f"|----[ {value} ]----|" for value in resist_vals])
        return f"<b>{schema_lines}</b>"
    #schema series
    def schema_case2(self, resist_vals):
        schema_lines = "-".join([f"----[{value}]----" for value in resist_vals])
        return f"<b>{schema_lines}</b>"
    
    def schema_case3(self,  resist_vals):
        r1_val = resist_vals[0]
        r2_val = resist_vals[1]
        schema_lines = f"{self.schema_case2([r1_val])} + {self.schema_case1([r2_val, r2_val])}"
        return schema_lines
    
    def schema_case4(self,  resist_vals):
        r1_val = resist_vals[0]
        r2_val = resist_vals[1]
        schema_lines = f"{self.schema_case1([r1_val, r1_val])} + {self.schema_case1([r2_val, r2_val])}"
        return schema_lines

    def schema(self, best_association):
        # Clear le schema precedant
        for i in reversed(range(self.schematic_layout.count())):
            self.schematic_layout.itemAt(i).widget().setParent(None)

        
        schema_label = QLabel(self)
        schema_label.setAlignment(Qt.AlignCenter)
        self.schematic_layout.addWidget(schema_label)

        if " + " in best_association and "//" in best_association:
            valeurs1 = [float(value) for value in re.findall(r'\d+', best_association)]
            schema_text = self.schema_case3(valeurs1)

        elif "//" in best_association and " + " in best_association:
            valeurs1 = [float(value) for value in re.findall(r'\d+', best_association)]
            schema_text = self.schema_case4(valeurs1)
           
            
        elif " + " in best_association:
            valeurs = [int(value) for value in best_association.split(" + ")]
            schema_text = self.schema_case2(valeurs)

        elif "//" in best_association:
           valeurs = [int(value) for value in best_association.split(" // ")]
           schema_text = self.schema_case1(valeurs)

        else:
            schema_text = "No schematic available"

        schema_label.setText(schema_text)
 # message d'alerte d'existance de resistance cible 
    def afficheMessage1(self):
        print("Message1 envoyé")
        message = QMessageBox()
        message.setText(" <b>Cette valeur existe deja dans la serie E6</b>")
        
        message.setWindowTitle("Valeur Existante")
        message.setStandardButtons(QMessageBox.Ok)
        message.setStyleSheet("background-color: white;")
        message.exec_()

        # Center the message box
        message.setGeometry(
            self.geometry().center().x() - message.width() // 2,
            self.geometry().center().y() - message.height() // 2,
            message.width(),
            message.height()
        )
        message.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        
#message d'alerte de valeur invalide 
    def afficheMessage2(self):
         print("Message2 envoyé")
         message2 = QMessageBox()
         message2.setText(" <b>Entrez une valeur de resistance en ohm</b>")
         
         message2.setWindowTitle("Valeur Invalide")
         message2.setStandardButtons(QMessageBox.Ok)
         message2.setStyleSheet("background-color: white;")
         message2.exec_()

         # Center the message box
         message2.setGeometry(
             self.geometry().center().x() - message2.width() // 2,
             self.geometry().center().y() - message2.height() // 2,
             message2.width(),
             message2.height()
         )
         message2.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)

#interface de l'application 
    def init_ui(self):
        self.setStyleSheet("background-color: lightblue;")

        self.label = QLabel('Valeur cible de résistance (ohms):')
        #self.label.setStyleSheet("background-color: white;")
        font1 = self.label.font()
        font1.setPointSize(12)  
        self.label.setFont(font1)

        self.input = QLineEdit()
        self.input.setStyleSheet("background-color: white;")
        font2 = self.input.font()
        font2.setPointSize(12)  
        self.input.setFont(font2)

        self.bouton = QPushButton('Calculer')
        self.bouton.clicked.connect(self.calcule)
        self.bouton.setStyleSheet("background-color: white;")
        font3 = self.bouton.font()
        font3.setPointSize(14)  
        self.bouton.setFont(font3)

        self.output1 = QLabel('Meilleure association : ')
        font4 = self.output1.font()
        font4.setPointSize(12)  
        self.output1.setFont(font4)
        
        self.output2 = QLabel('Valeur de résistance obtenue : ')
        font5 = self.output2.font()
        font5.setPointSize(12)  
        self.output2.setFont(font5)
        
        #self.output1.setStyleSheet("background-color: white;")
        #self.output2.setStyleSheet("background-color: white;")

        self.resultat1 = QLabel('Résultats :')
        self.resultat1 = QLabel()
        font6 = self.resultat1.font()
        font6.setPointSize(14)  
        self.resultat1.setFont(font6)

        self.resultat2 = QLabel(' ')
        self.resultat2 = QLabel()
        font7 = self.resultat2.font()
        font7.setPointSize(14)  
        self.resultat2.setFont(font7)

        hbox1 = QHBoxLayout()
        hbox1.addWidget(self.output1)
        hbox1.addStretch()
        hbox1.addWidget(self.resultat1)

        hbox2 = QHBoxLayout()
        hbox2.addWidget(self.output2)
        hbox2.addStretch()
        hbox2.addWidget(self.resultat2)
        
        hbox3 = QHBoxLayout()
        hbox3.addStretch(1)
        hbox3.addWidget(self.bouton)
        hbox3.addStretch(1)

        vbox = QVBoxLayout()
        vbox.addStretch(1)
        vbox.addWidget(self.label)
        vbox.addStretch()
        vbox.addWidget(self.input)
        vbox.addStretch(1)
        vbox.addLayout(hbox3)
        vbox.addStretch(1)
        vbox.addLayout(hbox1)
        vbox.addStretch()
        vbox.addLayout(hbox2)
        vbox.addStretch(1)
        self.schematic_layout = QVBoxLayout()
        vbox.addLayout(self.schematic_layout)
        vbox.addStretch(1)

        self.setLayout(vbox)

        self.setWindowTitle('Choix de resistances serie E6')
        self.setGeometry(500, 500, 500, 500)

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = AppInterface()
    window.show()
    sys.exit(app.exec_())
