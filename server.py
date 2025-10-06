import json
from flask import Flask,render_template,request,redirect,flash,url_for



place_max = 12

def loadClubs():
    with open('clubs.json') as c:
         listOfClubs = json.load(c)['clubs']
         return listOfClubs


def loadCompetitions():
    with open('competitions.json') as comps:
         listOfCompetitions = json.load(comps)['competitions']
         return listOfCompetitions

def saveCompetitions(competitions):
    with open('competitions.json', 'w') as comps:
        json.dump({'competitions': competitions}, comps, indent=4)

def saveClubs(clubs):
    with open('clubs.json', 'w') as c:
        json.dump({'clubs': clubs}, c, indent=4)


app = Flask(__name__)
app.secret_key = 'something_special'

# Les données seront rechargées à chaque requête pour s'assurer qu'elles sont à jour

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/showSummary',methods=['POST'])
def showSummary():
    clubs = loadClubs()
    competitions = loadCompetitions()
    club = next((club for club in clubs if club['email'] == request.form['email']), None)
    if club is None:
        flash('Adresse incorrecte')
        return render_template('index.html')
    return render_template('welcome.html',club=club,competitions=competitions)


@app.route('/book/<competition>/<club>')
def book(competition,club):
    clubs = loadClubs()
    competitions = loadCompetitions()
    foundClub = [c for c in clubs if c['name'] == club][0]
    foundCompetition = [c for c in competitions if c['name'] == competition][0]
    if foundClub and foundCompetition:
        return render_template('booking.html',club=foundClub,competition=foundCompetition)
    else:
        flash("Something went wrong-please try again")
        return render_template('welcome.html', club=club, competitions=competitions)


@app.route('/purchasePlaces',methods=['POST'])
def purchasePlaces():
    clubs = loadClubs()
    competitions = loadCompetitions()
    competition = next((c for c in competitions if c['name'] == request.form['competition']), None)
    club = next((c for c in clubs if c['name'] == request.form['club']), None)
    

    place_dispo = int(competition['numberOfPlaces'])
    club_points = int(club['points'])
    
    try:
        placesRequired = int(request.form['places'])
    except ValueError:
        flash("Le nombre de places doit être un entier valide.")
        return render_template('welcome.html', club=club, competitions=competitions)

    if placesRequired <= 0:
        flash("Le nombre de places doit être un entier positif.")
        return render_template('welcome.html', club=club, competitions=competitions)

    elif placesRequired > place_dispo:
        flash("Pas assez de place disponible pour cette compétition")
        return render_template('welcome.html', club=club, competitions=competitions)
    
    elif placesRequired > place_max:
        flash(f"Vous ne pouvez pas réserver plus de {place_max} places par compétition")
        return render_template('welcome.html', club=club, competitions=competitions)
    
    elif placesRequired > club_points:
        flash("Votre club ne dispose pas d'assez de points pour cette réservation")
        return render_template('welcome.html', club=club, competitions=competitions)
    
    else:
        competition['numberOfPlaces'] = str(place_dispo - placesRequired)
        club['points'] = str(club_points - placesRequired)
        flash(f"Réservation réussite pour {placesRequired} place(s)")
        
        # Sauvegarder les modifications
        saveCompetitions(competitions)
        saveClubs(clubs)

    return render_template('welcome.html', club=club, competitions=competitions)


# TODO: Add route for points display



@app.route('/logout')
def logout():
    return redirect(url_for('index'))

@app.route('/points')
def showPoints():
    clubs = loadClubs()
    return render_template('points.html', clubs=clubs)

@app.route('/welcome')
def welcome():
    clubs = loadClubs()
    competitions = loadCompetitions()
    club = clubs[0] 
    return render_template('welcome.html', club=club, competitions=competitions)

@app.route('/dashboard')
def dashboard():
    clubs = loadClubs()
    competitions = loadCompetitions()
    return render_template('dashboard.html', competitions=competitions, clubs=clubs)
