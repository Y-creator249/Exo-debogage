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


app = Flask(__name__)
app.secret_key = 'something_special'

competitions = loadCompetitions()
clubs = loadClubs()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/showSummary',methods=['POST'])
def showSummary():
    club = next((club for club in clubs if club['email'] == request.form['email']), None)
    if club is None:
        flash('Adresse incorrecte')
        return render_template('index.html')
    return render_template('welcome.html',club=club,competitions=competitions)


@app.route('/book/<competition>/<club>')
def book(competition,club):
    foundClub = [c for c in clubs if c['name'] == club][0]
    foundCompetition = [c for c in competitions if c['name'] == competition][0]
    if foundClub and foundCompetition:
        return render_template('booking.html',club=foundClub,competition=foundCompetition)
    else:
        flash("Something went wrong-please try again")
        return render_template('welcome.html', club=club, competitions=competitions)


@app.route('/purchasePlaces',methods=['POST'])
def purchasePlaces():
    competition = next((c for c in competitions if c['name'] == request.form['competition']), None)
    club = next((c for c in clubs if c['name'] == request.form['club']), None)
    placesRequired = int(request.form['places'])

    place_dispo = int(competition['numberOfPlaces'])
    club_points = int(club['points'])
    
    if placesRequired > place_dispo:
        flash("Pas assez de place disponible pour cette compétition")
    else:
        competition['numberOfPlaces'] = place_dispo - placesRequired

    if placesRequired > place_max:
        flash(f"Vous ne pouvez pas réserver plus de {place_max} places par compétition")
    
    if placesRequired > club_points:
        flash("Votre club ne dispose pas d'assez de points pour cette réservation")
    else:
        club['points'] = club_points - placesRequired
        competition['numberOfPlaces'] = place_dispo - placesRequired

    
    
    return render_template('welcome.html', club=club, competitions=competitions)


# TODO: Add route for points display


@app.route('/logout')
def logout():
    return redirect(url_for('index'))