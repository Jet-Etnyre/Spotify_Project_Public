import os
from dotenv import load_dotenv

# Load environment variables from a custom .env file if present
load_dotenv(dotenv_path="spotify.env")

from flask import Flask, session, url_for, request, redirect, render_template
from spotipy import Spotify
from spotipy.oauth2 import SpotifyOAuth
from spotipy.cache_handler import FlaskSessionCacheHandler
from spotipy.exceptions import SpotifyException
import numpy as np
import pandas as pd

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SPOTIFY_SECRET_KEY', os.urandom(64))

client_id = os.environ.get('SPOTIPY_CLIENT_ID')
client_secret = os.environ.get('SPOTIPY_CLIENT_SECRET')
redirect_uri = os.environ.get('SPOTIFY_REDIRECT_URI', 'http://localhost:5000/callback')
scope = 'playlist-read-private,playlist-read-collaborative,playlist-modify-private,playlist-modify-public,user-top-read,user-read-recently-played,playlist-read-private user-library-read,user-library-modify'

if not client_id or not client_secret:
    raise RuntimeError("SPOTIPY_CLIENT_ID and SPOTIPY_CLIENT_SECRET must be set in your spotify.env file.") #stop program if the environment variables are not set

cacheHandler = FlaskSessionCacheHandler(session)
spOAuth = SpotifyOAuth(
    client_id=client_id,
    client_secret=client_secret,
    redirect_uri=redirect_uri,
    scope=scope,
    cache_handler=cacheHandler,
    show_dialog=True
)
sp = Spotify(auth_manager=spOAuth)


@app.route('/') #route for the home page
def home():
    if not spOAuth.validate_token(cacheHandler.get_cached_token()): #if the user is not already logged in, have them log in
        authURL = spOAuth.get_authorize_url()
        return redirect(authURL)
    return render_template('index.html') #render the home page template

@app.route('/callback') #route for the callback URI
def callback():
    spOAuth.get_access_token(request.args['code']) #get the access token from the callback URI
    return redirect(url_for('home'))

@app.route('/get_playlists') #route for the playlists page
def get_playlists():
    token_info = spOAuth.get_cached_token()
    if not spOAuth.validate_token(token_info):
        return redirect(url_for('home'))
    sp = Spotify(auth=token_info['access_token'])

    playlists = sp.current_user_playlists() #get the user's playlists
    playlistsInfo = [
        (
            pl['name'],
            pl['external_urls']['spotify'],
            pl['images'][0]['url'] if pl['images'] else None
        )
        for pl in playlists['items']
    ] # get the name, URL, and image of each playlist
    return render_template('playlists.html', playlists=playlistsInfo) #render the playlists template with the playlists data


@app.route('/get_top_artists')  # route for the top artists page
def get_top_artists():
    token_info = spOAuth.get_cached_token()
    if not spOAuth.validate_token(token_info):
        return redirect(url_for('home'))
    sp = Spotify(auth=token_info['access_token'])
    
    # Get the time range from the query parameter (default to 'medium_term')
    time_range = request.args.get('time_range', 'medium_term')

    # Get the user's top artists for the specified time range
    top_artists = sp.current_user_top_artists(time_range=time_range, limit=10)
    topArtistsInfo = [(artist['name'], artist['external_urls']['spotify'], artist['images']) for artist in top_artists['items']] # get the name and URL of each artist

    return render_template('top_artists.html', artists=topArtistsInfo, time_range=time_range)

@app.route('/get_top_albums')
def get_top_albums():
    token_info = spOAuth.get_cached_token()
    if not spOAuth.validate_token(token_info):
        return redirect(url_for('home'))
    sp = Spotify(auth=token_info['access_token'])
    
    # Get the time range from the query parameter (default to 'medium_term')
    time_range = request.args.get('time_range', 'medium_term')

    # Get the user's top albums for the specified time range
    top_tracks = sp.current_user_top_tracks(time_range=time_range, limit=50)
    albumDict = {}
    for track in top_tracks['items']:
        album = track['album']
        # Only count albums with 7 or more tracks
        if album['total_tracks'] < 7:
            continue
        if album['id'] not in albumDict:
            albumDict[album['id']] = {
                'name': album['name'],
                'url': album['external_urls']['spotify'],
                'images': album['images'], 
                'count': 1
            }
        else:
            albumDict[album['id']]['count'] += 1

    mostListenedAlbums = sorted(albumDict.values(), key=lambda x: x['count'], reverse=True)[:10]
    topAlbumsInfo = [(album['name'], album['url'], album['images'], album['count']) for album in mostListenedAlbums]

    return render_template('top_albums.html', albums=topAlbumsInfo, time_range=time_range)

@app.route('/get_top_tracks')  # route for the top tracks page
def get_top_tracks():
    token_info = spOAuth.get_cached_token()
    if not spOAuth.validate_token(token_info):
        return redirect(url_for('home'))
    sp = Spotify(auth=token_info['access_token'])

    # Get the time range from the query parameter (default to 'medium_term')
    time_range = request.args.get('time_range', 'medium_term')

    # Get the user's top tracks for the specified time range
    top_tracks = sp.current_user_top_tracks(time_range=time_range)
    topTracksInfo = [(track['name'], track['external_urls']['spotify'], track['album']['images']) for track in top_tracks['items']]  # get the name and URL of each track

    return render_template('top_tracks.html', tracks=topTracksInfo, time_range=time_range)  # render the top tracks template with the tracks data

@app.route('/get_recently_played') #route for the recently played tracks page
def get_recently_played():
    token_info = spOAuth.get_cached_token()
    if not spOAuth.validate_token(token_info):
        return redirect(url_for('home'))
    sp = Spotify(auth=token_info['access_token'])
    
    recently_played = sp.current_user_recently_played() #get the user's recently played tracks
    recentlyPlayedInfo = [
        (
            track['track']['name'],
            track['track']['external_urls']['spotify'],
            track['track']['album']['images'][0]['url'] if track['track']['album']['images'] else None
        )
        for track in recently_played['items']
    ] # get the name, URL, and album image of each track
    return render_template('recently_played.html', tracks=recentlyPlayedInfo) #render the recently played tracks template with the tracks data

@app.route('/create_new_sorted_playlists')  # route for sorting playlists
def create_new_sorted_playlists():
    token_info = spOAuth.validate_token(spOAuth.get_cached_token())

    if not token_info:
        return redirect(url_for('home'))

    sp = Spotify(auth=token_info['access_token'])

    playlist_selection = request.args.getlist('playlist_selection')
    playlists = sp.current_user_playlists()
    playlistsInfo = [
        (
            pl['name'],
            pl['external_urls']['spotify'],
            pl['images'][0]['url'] if pl['images'] else None,
            pl['id']
        )
        for pl in playlists['items']
    ]

    # Handle multiple playlist selection
    if not playlist_selection:
        # No playlists selected, return empty or show error
        return render_template('show_dataframe.html', table="<p>No playlists selected.</p>")
    elif len(playlist_selection) == len(playlistsInfo):
        # All playlists selected (when "Select All" is used)
        selected_playlists = playlistsInfo
    else:
        # Filter selected playlists based on names
        selected_playlists = [pl for pl in playlistsInfo if pl[0] in playlist_selection]

    all_tracks = []
    seen_keys = set()
    for playlist in selected_playlists:
        playlist_id = playlist[3]
        results = sp.playlist_tracks(playlist_id)
        tracks = results['items']

        # Handle pagination if playlist has more than 100 tracks
        while results['next']:
            results = sp.next(results)
            tracks.extend(results['items'])

        for item in tracks:
            track = item['track']
            if (
                track
                and track.get('id')
                and not track.get('is_local', False)
                and track.get('type') == 'track'
            ):
                # Create a deduplication key based on track name and primary artist
                key = (
                    track['name'].strip().lower(),
                    track['artists'][0]['name'].strip().lower()
                )
                if key not in seen_keys:
                    all_tracks.append(track)
                    seen_keys.add(key)

    # Filter valid Spotify track IDs
    valid_ids = [track['id'] for track in all_tracks if track and track.get('id') and not track.get('is_local', False)] 

    df_tracks = { 'id': [], 'name': [], 'artist': [], 'album': [], 'popularity': [], 'release_date': [], 'image': [] }
    df_tracks = pd.DataFrame(df_tracks)
    for track in all_tracks:
        if track and track.get('id') in valid_ids:
            df_tracks.loc[len(df_tracks)] = [
                track['id'],
                track['name'],
                track['artists'][0]['name'],
                track['album']['name'],
                track.get('popularity'),
                track['album']['release_date'],
                track['album']['images'][0]['url'] if track['album']['images'] else None
            ]

    return render_template('show_dataframe.html', df_tracks=df_tracks)


@app.route('/select_playlist')
def select_playlist():
    token_info = spOAuth.get_cached_token()
    if not spOAuth.validate_token(token_info):
        return redirect(url_for('home'))
    sp = Spotify(auth=token_info['access_token'])

    playlists = sp.current_user_playlists()
    playlistsInfo = [
        (
            pl['name'],
            pl['external_urls']['spotify'],
            pl['images'][0]['url'] if pl['images'] else None,
            pl['id']
        )
        for pl in playlists['items']
    ]
    return render_template('select_playlist.html', playlists=playlistsInfo)

@app.route('/logout') #route for the logout page
def logout():
    session.clear()
    return redirect(url_for('home'))

if __name__ == '__main__': #run the app
    app.run(debug=True) #as we make changes, the server will automatically restart
