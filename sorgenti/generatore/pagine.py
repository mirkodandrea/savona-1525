"""gioco.html da scena.html: la stessa pagina e lo stesso programma, con un'altra porta d'ingresso. Uso: pagine.py scena.html gioco.html
Si modifica solo scena.html; il programma guarda data-modo per sapere se e' la visita o il gioco."""
import sys
s = open(sys.argv[1], encoding='utf8').read()
def cambia(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a); s = s.replace(a, b)
cambia('<html lang="it">', '<html lang="it" data-modo="gioco">')
cambia('<title>Savona, 1525</title>', '<title>Savona, 1525: il gioco</title>')
i = s.index('<meta name="claude:search" content="'); j = s.index('">', i)
s = s[:i]+'<meta name="description" content="Corri, arrampicati e salta da un tetto all\'altro nella Savona del 1525, tra la gente che la abita. Si gioca nel browser, con tastiera, tocco o gamepad.'+s[j:]
open(sys.argv[2], 'w', encoding='utf8').write(s)
