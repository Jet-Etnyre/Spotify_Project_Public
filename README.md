# Spotify Data Dashboard  

A Flask-based web application that gives users personalized insights into their Spotify listening habits by leveraging the **Spotify Web API** through Spotipy.  

---

## Features
- View your **top tracks, albums, and artists** over 4 weeks, 6 months, and 1 year  
- Browse your **Spotify playlists** with names, cover images, and links  
- See your **recently played tracks** with album art  
- Create and explore **sorted playlists** with deduplicated tracks  
- Dynamic, user-friendly web interface powered by Flask and Pandas  

---

## Data Engine  

The app uses **Spotipy**, a Python client for the Spotify Web API, to collect listening data and Flask to display interactive dashboards.  

### How it Works
- The user logs in with their Spotify account via OAuth2.  
- Spotipy retrieves playlists, recently played tracks, and top artists/albums/tracks.  
- Data is processed with **Pandas** and rendered into Flask templates.  
- Playlist sorting removes duplicates and supports multi-playlist selection.  

---

## 📁 Project Contents
├── README.md                # Project overview and setup instructions  
├── main.py                  # Flask app entry point and route logic  
├── spotify.env              # Environment file for Spotify credentials (not included in repo)  
├── static/                  # CSS, images, and frontend assets  
├── templates/               # HTML templates for Flask (e.g. index.html, playlists.html, tracks.html)  
└── requirements.txt         # Python dependencies  

---

## 🚧 Status  
This project is a work in progress. Core features for top tracks, albums, artists, playlists, and recently played are complete — currently improving playlist sorting and UI visualization.  

---

## Dependencies  
- [Flask](https://flask.palletsprojects.com/) – Web framework for Python  
- [Spotipy](https://spotipy.readthedocs.io/) – Python client for the Spotify Web API  
- [python-dotenv](https://pypi.org/project/python-dotenv/) – Manage environment variables securely  
- [Pandas](https://pandas.pydata.org/) / [NumPy](https://numpy.org/) – Data handling and processing  

---

## 📺 Resources
- Initial YouTube tutorial used to get started: https://youtu.be/2if5xSaZJlg?si=Qlapkzps6Z_EHOjM

---

## 📜 License  
This project is open-source and available under the **MIT License**.  

Spotify® is a registered trademark of Spotify AB. This site is **not affiliated with or endorsed by Spotify**.  

This project is for educational and personal use only.
I am not affiliated with Spotify in any way.
All data access follows Spotify’s official Web API Terms of Service
.
