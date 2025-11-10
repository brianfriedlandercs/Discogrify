# Discogr-ify

A Python desktop application that creates comprehensive Spotify playlists containing an artist's complete discography.

## Overview

Discogr-ify is a GUI application built with Tkinter that uses the Spotify Web API to search for artists, fetch their entire discography (albums, singles, and compilations), and automatically create a playlist with all their tracks.

## Features

- **User-Friendly GUI**: Simple and intuitive interface built with Tkinter
- **Spotify Authentication**: Secure OAuth2 authentication with credential persistence
- **Artist Search**: Search and select from multiple artist matches
- **Complete Discography**: Fetches all albums, singles, and compilations where the artist is the primary artist
- **Duplicate Removal**: Automatically removes duplicate tracks based on name and duration
- **Batch Processing**: Efficiently adds tracks to playlists in batches of 100
- **Real-time Status Updates**: Live logging of progress during playlist creation
- **Background Processing**: Non-blocking playlist creation using threading

## Requirements

### Dependencies

```
tkinter (usually included with Python)
spotipy
```

Install dependencies using:
```bash
pip install spotipy
```

### Spotify API Credentials

You need to register your application with Spotify to obtain API credentials:

1. Go to [Spotify Developer Dashboard](https://developer.spotify.com/dashboard)
2. Log in with your Spotify account
3. Click "Create App"
4. Fill in the application details:
   - **App Name**: Choose any name (e.g., "Discogr-ify")
   - **App Description**: Brief description
   - **Redirect URI**: `http://127.0.0.1:8888/callback`
5. After creating the app, you'll receive:
   - **Client ID**
   - **Client Secret**

## Installation

1. Clone or download this repository
2. Install required dependencies:
   ```bash
   pip install spotipy
   ```
3. Run the application:
   ```bash
   python Discogrify.py
   ```

## Usage

### 1. Setup Spotify API Credentials

- Enter your **Client ID** (from Spotify Developer Dashboard)
- Enter your **Client Secret** (from Spotify Developer Dashboard)
- Verify the **Redirect URI** is set to `http://127.0.0.1:8888/callback`
- Click **Save Credentials** to persist them (stored in `config.json`)

### 2. Authenticate

- Click the **Authenticate** button
- Your browser will open for Spotify authorization
- Log in and grant permissions
- You'll be redirected back (the app handles the callback)
- The status will show your Spotify username when successful

### 3. Search for an Artist

- Enter an artist name in the search field
- Click **Search** or press Enter
- Select the correct artist from the results list (shows follower count for verification)

### 4. Create Playlist

- With an artist selected, click **Create Playlist**
- The application will:
  - Fetch all albums/singles/compilations where the artist is primary
  - Extract all unique tracks
  - Create a new public playlist in your Spotify account
  - Add all tracks to the playlist
- Progress is shown in the Status log area

### 5. Access Your Playlist

- Once complete, check your Spotify account
- The playlist will be named: `[Artist Name] - Complete Discography`
- The playlist URL is also displayed in the status log

## Configuration

The application saves credentials in `config.json` in the same directory. This file contains:

```json
{
  "client_id": "your_client_id",
  "client_secret": "your_client_secret",
  "redirect_uri": "http://127.0.0.1:8888/callback"
}
```

**Note**: Keep your `client_secret` secure and don't share it publicly.

## How It Works

### Authentication Flow
1. Uses Spotify OAuth2 with `SpotifyOAuth` from spotipy
2. Requires `playlist-modify-public` and `playlist-modify-private` scopes
3. Credentials are cached by spotipy for subsequent runs

### Discography Fetching
1. Searches for artist using Spotify's search API
2. Fetches all albums/singles/compilations using `artist_albums` endpoint
3. Filters for releases where the artist is the **primary artist** (first in artist list)
4. Removes duplicate albums based on name and release year
5. For each album, fetches all tracks
6. Removes duplicate tracks based on name and duration

### Playlist Creation
1. Creates a new public playlist in the authenticated user's account
2. Adds tracks in batches of 100 (Spotify API limit)
3. Uses threading to prevent GUI freezing during long operations

## Code Structure

### Main Classes

#### `DiscogrifyGUI`
The main application class that handles the GUI and Spotify integration.

**Key Methods:**
- `load_config()`: Loads saved credentials from config.json
- `save_config()`: Saves credentials to config.json
- `create_widgets()`: Builds the GUI interface
- `authenticate()`: Authenticates with Spotify using OAuth2
- `search_artist()`: Searches for artists using Spotify API
- `get_artist_albums(artist_id)`: Fetches all albums for an artist
- `get_album_tracks(album_id)`: Fetches all tracks from an album
- `create_playlist_worker()`: Background thread that creates the playlist
- `log(message)`: Adds status messages to the log display

### GUI Components

- **Credentials Frame**: Input fields for API credentials with save/authenticate buttons
- **Artist Search Frame**: Search field and button
- **Search Results Frame**: Listbox showing matching artists
- **Create Playlist Button**: Main action button
- **Status Frame**: Scrollable text log showing real-time progress

## API Rate Limits

Spotify API has rate limits. For artists with very large discographies (1000+ tracks), the application may need time to process all albums. The application handles pagination automatically.

## Troubleshooting

### Authentication Issues
- Ensure your Client ID and Client Secret are correct
- Verify the Redirect URI matches exactly: `http://127.0.0.1:8888/callback`
- Check that port 8888 is not in use by another application
- Delete cached token files (`.cache-*`) and try re-authenticating

### No Artists Found
- Check your internet connection
- Verify you're authenticated successfully
- Try different search terms or the exact artist name

### Playlist Creation Fails
- Ensure you're authenticated
- Check that you have an active Spotify account (free or premium)
- Verify the artist has available tracks

### Duplicate Tracks
The app attempts to remove duplicates based on track name and duration, but some duplicates may remain due to:
- Remastered versions with different durations
- Live versions vs studio versions
- Different album releases of the same song

## Limitations

- Only fetches releases where the artist is the **primary artist** (not features)
- Duplicate detection is based on exact name match and duration
- Cannot distinguish between original and remastered versions
- Requires manual artist selection from search results
- Playlist is always created as public

## Future Enhancements

Potential improvements:
- Option to create private playlists
- Filter by album type (albums only, singles only, etc.)
- Include/exclude compilations
- Custom playlist naming
- Support for multiple artists at once
- Better duplicate detection (using ISRC codes)
- Playlist sorting options (chronological, alphabetical, etc.)

## License

This project is provided as-is for personal use.

## Credits

- Built with [Spotipy](https://spotipy.readthedocs.io/) - Spotify Web API library for Python
- Uses [Tkinter](https://docs.python.org/3/library/tkinter.html) for GUI

## Disclaimer

This application is not affiliated with Spotify. You must have a Spotify account and comply with Spotify's Terms of Service when using this application.
