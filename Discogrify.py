import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import spotipy
from spotipy.oauth2 import SpotifyOAuth
from collections import OrderedDict
import json
import os
import threading

CONFIG_FILE = "config.json"

class DiscogrifyGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Discogr-ify - Spotify Discography Playlist Creator")
        self.root.geometry("700x800")
        self.root.resizable(False, False)

        self.sp = None
        self.search_results = []
        self.selected_artist = None

        # Load saved credentials if they exist
        self.load_config()

        # Create UI
        self.create_widgets()

    def load_config(self):
        """Load saved configuration from file"""
        self.config = {
            'client_id': '',
            'client_secret': '',
            'redirect_uri': 'http://127.0.0.1:8888/callback'
        }

        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, 'r') as f:
                    saved_config = json.load(f)
                    self.config.update(saved_config)
            except Exception as e:
                print(f"Error loading config: {e}")

    def save_config(self):
        """Save configuration to file"""
        try:
            with open(CONFIG_FILE, 'w') as f:
                json.dump(self.config, f, indent=2)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save config: {e}")

    def create_widgets(self):
        # Title
        title_label = tk.Label(self.root, text="Discogr-ify", font=("Arial", 24, "bold"))
        title_label.pack(pady=10)

        subtitle_label = tk.Label(self.root, text="Create Spotify playlists with complete artist discographies",
                                 font=("Arial", 10))
        subtitle_label.pack(pady=5)

        # Credentials Frame
        creds_frame = tk.LabelFrame(self.root, text="Spotify API Credentials", padx=10, pady=10)
        creds_frame.pack(padx=20, pady=10, fill="x")

        tk.Label(creds_frame, text="Client ID:").grid(row=0, column=0, sticky="w", pady=5)
        self.client_id_entry = tk.Entry(creds_frame, width=50)
        self.client_id_entry.grid(row=0, column=1, pady=5, padx=5)
        self.client_id_entry.insert(0, self.config.get('client_id', ''))

        tk.Label(creds_frame, text="Client Secret:").grid(row=1, column=0, sticky="w", pady=5)
        self.client_secret_entry = tk.Entry(creds_frame, width=50, show="*")
        self.client_secret_entry.grid(row=1, column=1, pady=5, padx=5)
        self.client_secret_entry.insert(0, self.config.get('client_secret', ''))

        tk.Label(creds_frame, text="Redirect URI:").grid(row=2, column=0, sticky="w", pady=5)
        self.redirect_uri_entry = tk.Entry(creds_frame, width=50)
        self.redirect_uri_entry.grid(row=2, column=1, pady=5, padx=5)
        self.redirect_uri_entry.insert(0, self.config.get('redirect_uri', 'http://127.0.0.1:8888/callback'))

        # Buttons frame for credentials
        creds_btn_frame = tk.Frame(creds_frame)
        creds_btn_frame.grid(row=3, column=0, columnspan=2, pady=10)

        save_btn = tk.Button(creds_btn_frame, text="Save Credentials", command=self.save_credentials,
                            bg="#1DB954", fg="white", padx=10)
        save_btn.pack(side="left", padx=5)

        auth_btn = tk.Button(creds_btn_frame, text="Authenticate", command=self.authenticate,
                           bg="#1DB954", fg="white", padx=10)
        auth_btn.pack(side="left", padx=5)

        self.auth_status_label = tk.Label(creds_frame, text="Not authenticated", fg="red")
        self.auth_status_label.grid(row=4, column=0, columnspan=2)

        # Artist Search Frame
        search_frame = tk.LabelFrame(self.root, text="Artist Search", padx=10, pady=10)
        search_frame.pack(padx=20, pady=10, fill="x")

        tk.Label(search_frame, text="Artist Name:").grid(row=0, column=0, sticky="w", pady=5)
        self.artist_entry = tk.Entry(search_frame, width=40)
        self.artist_entry.grid(row=0, column=1, pady=5, padx=5)
        self.artist_entry.bind('<Return>', lambda e: self.search_artist())

        search_btn = tk.Button(search_frame, text="Search", command=self.search_artist,
                              bg="#1DB954", fg="white", padx=15)
        search_btn.grid(row=0, column=2, padx=5)

        # Search Results Frame
        results_frame = tk.LabelFrame(self.root, text="Search Results", padx=10, pady=10)
        results_frame.pack(padx=20, pady=10, fill="both", expand=True)

        # Listbox with scrollbar
        scrollbar = tk.Scrollbar(results_frame)
        scrollbar.pack(side="right", fill="y")

        self.results_listbox = tk.Listbox(results_frame, height=8, yscrollcommand=scrollbar.set)
        self.results_listbox.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=self.results_listbox.yview)

        # Create Playlist Button
        create_btn = tk.Button(self.root, text="Create Playlist", command=self.create_playlist,
                              bg="#1DB954", fg="white", font=("Arial", 12, "bold"), padx=20, pady=10)
        create_btn.pack(pady=10)

        # Progress/Log Frame
        log_frame = tk.LabelFrame(self.root, text="Status", padx=10, pady=10)
        log_frame.pack(padx=20, pady=10, fill="both", expand=True)

        self.log_text = scrolledtext.ScrolledText(log_frame, height=10, state="disabled", wrap="word")
        self.log_text.pack(fill="both", expand=True)

    def log(self, message):
        """Add message to log"""
        self.log_text.config(state="normal")
        self.log_text.insert("end", message + "\n")
        self.log_text.see("end")
        self.log_text.config(state="disabled")
        self.root.update()

    def save_credentials(self):
        """Save credentials to config file"""
        self.config['client_id'] = self.client_id_entry.get().strip()
        self.config['client_secret'] = self.client_secret_entry.get().strip()
        self.config['redirect_uri'] = self.redirect_uri_entry.get().strip()
        self.save_config()
        self.log("✓ Credentials saved successfully")
        messagebox.showinfo("Success", "Credentials saved successfully!")

    def authenticate(self):
        """Authenticate with Spotify"""
        client_id = self.client_id_entry.get().strip()
        client_secret = self.client_secret_entry.get().strip()
        redirect_uri = self.redirect_uri_entry.get().strip()

        if not client_id or not client_secret:
            messagebox.showerror("Error", "Please enter Client ID and Client Secret")
            return

        try:
            self.log("Authenticating with Spotify...")
            self.sp = spotipy.Spotify(auth_manager=SpotifyOAuth(
                client_id=client_id,
                client_secret=client_secret,
                redirect_uri=redirect_uri,
                scope='playlist-modify-public playlist-modify-private'
            ))

            # Test authentication
            user = self.sp.current_user()
            self.auth_status_label.config(text=f"✓ Authenticated as {user['display_name']}", fg="green")
            self.log(f"✓ Successfully authenticated as {user['display_name']}")
            messagebox.showinfo("Success", f"Authenticated as {user['display_name']}!")

        except Exception as e:
            self.auth_status_label.config(text="Authentication failed", fg="red")
            self.log(f"✗ Authentication failed: {e}")
            messagebox.showerror("Authentication Error", str(e))

    def search_artist(self):
        """Search for artist"""
        if not self.sp:
            messagebox.showerror("Error", "Please authenticate first")
            return

        artist_name = self.artist_entry.get().strip()
        if not artist_name:
            messagebox.showerror("Error", "Please enter an artist name")
            return

        try:
            self.log(f"Searching for '{artist_name}'...")
            results = self.sp.search(q=f'artist:{artist_name}', type='artist', limit=10)

            if not results['artists']['items']:
                self.log(f"✗ No artist found with name: {artist_name}")
                messagebox.showwarning("No Results", f"No artist found with name: {artist_name}")
                return

            self.search_results = results['artists']['items'][:5]

            # Clear listbox
            self.results_listbox.delete(0, tk.END)

            # Add results to listbox
            for artist in self.search_results:
                display_text = f"{artist['name']} (Followers: {artist['followers']['total']:,})"
                self.results_listbox.insert(tk.END, display_text)

            self.log(f"✓ Found {len(self.search_results)} artists")

        except Exception as e:
            self.log(f"✗ Search failed: {e}")
            messagebox.showerror("Search Error", str(e))

    def get_artist_albums(self, artist_id):
        """Get all albums from an artist where they are the primary artist"""
        albums = []
        results = self.sp.artist_albums(artist_id, album_type='album,single,compilation', limit=50)
        albums.extend(results['items'])

        # Handle pagination
        while results['next']:
            results = self.sp.next(results)
            albums.extend(results['items'])

        # Remove duplicates and filter for primary artist
        seen_albums = OrderedDict()
        for album in albums:
            if album['artists'] and album['artists'][0]['id'] == artist_id:
                album_key = (album['name'].lower(), album['release_date'][:4])
                if album_key not in seen_albums:
                    seen_albums[album_key] = album

        return list(seen_albums.values())

    def get_album_tracks(self, album_id):
        """Get all tracks from an album"""
        tracks = []
        results = self.sp.album_tracks(album_id, limit=50)
        tracks.extend(results['items'])

        while results['next']:
            results = self.sp.next(results)
            tracks.extend(results['items'])

        return tracks

    def create_playlist_worker(self):
        """Worker thread for creating playlist"""
        try:
            selection = self.results_listbox.curselection()
            if not selection:
                messagebox.showerror("Error", "Please select an artist from the search results")
                return

            selected_artist = self.search_results[selection[0]]
            artist_name = selected_artist['name']
            artist_id = selected_artist['id']

            self.log(f"\n{'='*50}")
            self.log(f"Creating playlist for {artist_name}")
            self.log(f"{'='*50}")

            # Get albums
            self.log(f"Fetching discography for {artist_name}...")
            albums = self.get_artist_albums(artist_id)
            self.log(f"✓ Found {len(albums)} albums/singles/compilations (primary artist only)")

            # Get all tracks
            all_track_uris = []
            seen_tracks = set()

            for idx, album in enumerate(albums, 1):
                self.log(f"Processing album {idx}/{len(albums)}: {album['name']} ({album['release_date'][:4]})")

                tracks = self.get_album_tracks(album['id'])

                for track in tracks:
                    track_key = (track['name'].lower(), track['duration_ms'])
                    if track_key not in seen_tracks and track['uri']:
                        seen_tracks.add(track_key)
                        all_track_uris.append(track['uri'])

            self.log(f"✓ Total unique tracks found: {len(all_track_uris)}")

            if not all_track_uris:
                self.log("✗ No tracks found for this artist")
                messagebox.showwarning("No Tracks", "No tracks found for this artist")
                return

            # Create playlist
            user_id = self.sp.current_user()['id']
            playlist_name = f"{artist_name} - Complete Discography"
            playlist_description = f"Complete discography of {artist_name} (Generated by Discogr-ify)"

            self.log(f"\nCreating playlist: {playlist_name}")
            playlist = self.sp.user_playlist_create(
                user=user_id,
                name=playlist_name,
                public=True,
                description=playlist_description
            )

            playlist_id = playlist['id']

            # Add tracks in batches of 100
            self.log(f"Adding {len(all_track_uris)} tracks to playlist...")
            for i in range(0, len(all_track_uris), 100):
                batch = all_track_uris[i:i+100]
                self.sp.playlist_add_items(playlist_id, batch)
                self.log(f"Added tracks {i+1} to {min(i+100, len(all_track_uris))}")

            playlist_url = playlist['external_urls']['spotify']
            self.log(f"\n{'='*50}")
            self.log(f"✓ Playlist created successfully!")
            self.log(f"Playlist URL: {playlist_url}")
            self.log(f"{'='*50}\n")

            messagebox.showinfo("Success",
                              f"Playlist created successfully!\n\n"
                              f"Name: {playlist_name}\n"
                              f"Tracks: {len(all_track_uris)}\n\n"
                              f"Check your Spotify account!")

        except spotipy.exceptions.SpotifyException as e:
            self.log(f"✗ Spotify API Error: {e}")
            messagebox.showerror("Spotify Error", str(e))
        except Exception as e:
            self.log(f"✗ Error: {e}")
            messagebox.showerror("Error", str(e))

    def create_playlist(self):
        """Create playlist in background thread"""
        if not self.sp:
            messagebox.showerror("Error", "Please authenticate first")
            return

        # Run in background thread to prevent GUI freezing
        thread = threading.Thread(target=self.create_playlist_worker, daemon=True)
        thread.start()

def main():
    root = tk.Tk()
    app = DiscogrifyGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()