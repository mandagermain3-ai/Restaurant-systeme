# printer/print_ticket.py
import tempfile
import os
import sys

def print_ticket(text, printer_name=None):
    """Imprime un ticket sur l'imprimante Windows"""
    try:
        if sys.platform == 'win32':
            import win32print
            import win32ui
            
            # Créer un fichier temporaire
            with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
                f.write(text)
                temp_file = f.name
            
            # Imprimer
            if printer_name:
                hprinter = win32print.OpenPrinter(printer_name)
            else:
                hprinter = win32print.OpenPrinter(win32print.GetDefaultPrinter())
            
            try:
                win32print.StartDocPrinter(hprinter, 1, ("Ticket", None, "RAW"))
                win32print.StartPagePrinter(hprinter)
                
                with open(temp_file, 'rb') as f:
                    win32print.WritePrinter(hprinter, f.read())
                
                win32print.EndPagePrinter(hprinter)
                win32print.EndDocPrinter(hprinter)
            finally:
                win32print.ClosePrinter(hprinter)
            
            # Nettoyer
            os.unlink(temp_file)
            return True
        else:
            # Pour les tests sur Linux/Mac
            print("=== TICKET ===")
            print(text)
            print("==============")
            return True
    except Exception as e:
        print(f"Erreur d'impression: {e}")
        return False