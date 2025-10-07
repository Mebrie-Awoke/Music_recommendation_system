import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import r2_score, mean_squared_error
import tkinter as tk
from tkinter import PhotoImage, ttk
import webbrowser
import numpy as np

COLORS = {
    'primary': '#2E86AB',
    'secondary': '#A23B72',
    'accent': '#F18F01',
    'success': "#C0B4E9",
    'warning': '#FF6B6B',
    'background': "#EDF8F7",
    'text': "#B5CFB2",
    'card_bg': "#F1F8F0",
    'header_bg': '#2E86AB'
}

try:
    df = pd.read_csv("tcc_ceds_music.csv")    
    features = [
        "danceability", "loudness", "acousticness",
        "instrumentalness", "valence", "energy",
        "sadness", "feelings"
    ]

    missing_columns = [col for col in features + ["age"] if col not in df.columns]
    if missing_columns:
        print(f"Warning: Missing columns: {missing_columns}")
        for col in missing_columns:
            if col != "age":
                df[col] = 0.5  
            else:
                df[col] = 25   
    
    original_size = len(df)
    df = df.dropna(subset=features + ["age"])
    if len(df) < original_size:
        print(f"Warning: Removed {original_size - len(df)} rows with missing values")
    
   
    for feature in features + ["age"]:
        df[feature] = pd.to_numeric(df[feature], errors='coerce')
    
    df = df.dropna(subset=features + ["age"])
    print(f"Final dataset size: {len(df)} rows")
    
except FileNotFoundError:
    print("Error: Dataset file 'tcc_ceds_music.csv' not found.")
    print("Creating dummy data for demonstration...")
    np.random.seed(42)
    df = pd.DataFrame({
        'artist_name': ['Artist ' + str(i) for i in range(100)],
        'track_name': ['Track ' + str(i) for i in range(100)],
        'genre': ['Pop', 'Rock', 'Jazz', 'Classical', 'Hip-Hop'] * 20,
        'danceability': np.random.uniform(0, 1, 100),
        'loudness': np.random.uniform(0, 1, 100),
        'acousticness': np.random.uniform(0, 1, 100),
        'instrumentalness': np.random.uniform(0, 1, 100),
        'valence': np.random.uniform(0, 1, 100),
        'energy': np.random.uniform(0, 1, 100),
        'sadness': np.random.uniform(0, 1, 100),
        'feelings': np.random.uniform(0, 1, 100),
        'age': np.random.randint(15, 60, 100)
    })
    features = ["danceability", "loudness", "acousticness", "instrumentalness", 
                "valence", "energy", "sadness", "feelings"]

scaler = StandardScaler()
X = df[features]
X_scaled = scaler.fit_transform(X)
y = df["age"]

X_train, X_test, y_train, y_test = train_test_split(X_scaled, y, test_size=0.2, random_state=42)
model = LinearRegression()
model.fit(X_train, y_train)

y_pred = model.predict(X_test)
model_r2 = r2_score(y_test, y_pred)
model_mse = mean_squared_error(y_test, y_pred)

print(f"Model trained - R² Score: {model_r2:.3f}, MSE: {model_mse:.3f}")

def recommend_songs(user_features, top_n=5):
    user_pred = model.predict([user_features])[0]
    df["predicted_score"] = model.predict(X_scaled)
    df["distance"] = abs(df["predicted_score"] - user_pred)
    
    recs = df.sort_values("distance").head(top_n)[
        ["artist_name", "track_name", "genre", "predicted_score"]
    ]
    
    recs["link"] = recs.apply(
        lambda row: f"https://www.youtube.com/results?search_query={row['artist_name']}+{row['track_name']}",
        axis=1
    )
    return recs
def validate_inputs():
    """Validate all input values are between 0 and 1"""
    try:
        user_input = [
            float(danceability_var.get()),
            float(loudness_var.get()),
            float(acousticness_var.get()),
            float(instrumentalness_var.get()),
            float(valence_var.get()),
            float(energy_var.get()),
            float(sadness_var.get()),
            float(feelings_var.get())
        ]
        
        for value in user_input:
            if value < 0 or value > 1:
                return None, "Please enter values between 0 and 1"
        
        return user_input, None
        
    except ValueError:
        return None, "Please enter valid numbers"

def show_recommendations_server(user_input, recs):

    rec_window = tk.Toplevel(root)
    rec_window.title("🎵 Your Music Recommendations")
    rec_window.geometry("900x700")
    rec_window.configure(bg=COLORS['background'])
    rec_window.transient(root)  
    rec_window.grab_set()  
    
    rec_style = ttk.Style()
    rec_style.configure("Rec.TFrame", background=COLORS['background'])
    rec_style.configure("RecCard.TFrame", background=COLORS['card_bg'], relief="solid", borderwidth=1)
    rec_style.configure("RecHeader.TLabel", background=COLORS['secondary'], foreground="white", font=("Arial", 16, "bold"))
    
    header_frame = ttk.Frame(rec_window, style="Rec.TFrame")
    header_frame.pack(fill="x", pady=10)
    
    header_label = ttk.Label(header_frame, text="🎶 Your Personalized Music Recommendations", 
                            style="RecHeader.TLabel")
    header_label.pack(fill="x", ipady=20)
   
    pref_frame = ttk.Frame(rec_window, style="RecCard.TFrame")
    pref_frame.pack(fill="x", padx=20, pady=15)
    
    pref_label = ttk.Label(pref_frame, text="📊 Your Music Preferences:", 
                          font=("Arial", 12, "bold"), foreground=COLORS['primary'],
                          background=COLORS['card_bg'])
    pref_label.pack(pady=10)
    
    pref_text = f"💃 Danceability: {user_input[0]:.2f} | 🔊 Loudness: {user_input[1]:.2f}\n"
    pref_text += f"🎸 Acousticness: {user_input[2]:.2f} | 🎻 Instrumentalness: {user_input[3]:.2f}\n"
    pref_text += f"😊 Valence: {user_input[4]:.2f} | ⚡ Energy: {user_input[5]:.2f}\n"
    pref_text += f"😢 Sadness: {user_input[6]:.2f} | ❤️ Feelings: {user_input[7]:.2f}"
    
    pref_details = ttk.Label(pref_frame, text=pref_text, font=("Arial", 10),
                           background=COLORS['card_bg'], justify="center")
    pref_details.pack(pady=10)
    
    perf_label = ttk.Label(pref_frame, text=f"📈 Model Accuracy: R² = {model_r2:.3f}", 
                          font=("Arial", 10), foreground=COLORS['success'],
                          background=COLORS['card_bg'])
    perf_label.pack(pady=5)
    
    recs_frame = ttk.Frame(rec_window, style="Rec.TFrame")
    recs_frame.pack(fill="both", expand=True, padx=20, pady=10)
    canvas = tk.Canvas(recs_frame, bg=COLORS['background'], highlightthickness=0)
    scrollbar = ttk.Scrollbar(recs_frame, orient="vertical", command=canvas.yview)
    scrollable_frame = ttk.Frame(canvas, style="Rec.TFrame")
    
    scrollable_frame.bind(
        "<Configure>",
        lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
    )
    
    canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)
    
    recs_title = ttk.Label(scrollable_frame, text="🎵 Recommended Songs For You", 
                          font=("Arial", 14, "bold"), foreground=COLORS['secondary'],
                          background=COLORS['background'])
    recs_title.pack(pady=15)
    
    for idx, row in recs.iterrows():
        song_card = ttk.Frame(scrollable_frame, style="RecCard.TFrame")
        song_card.pack(fill="x", padx=10, pady=12, ipady=10)
        
        song_info_frame = ttk.Frame(song_card, style="RecCard.TFrame")
        song_info_frame.pack(fill="x", padx=15, pady=8)
        
        artist_track = ttk.Label(song_info_frame, 
                                text=f"🎤 {row['artist_name']} - {row['track_name']}",
                                font=("Arial", 12, "bold"), 
                                foreground=COLORS['primary'],
                                background=COLORS['card_bg'])
        artist_track.pack(anchor="w")
        
        details = ttk.Label(song_info_frame,
                           text=f"🎵 Genre: {row['genre']} | ⭐ Match Score: {row['predicted_score']:.2f}",
                           font=("Arial", 10),
                           foreground=COLORS['text'],
                           background=COLORS['card_bg'])
        details.pack(anchor="w", pady=(5, 0))
        
        button_frame = ttk.Frame(song_card, style="RecCard.TFrame")
        button_frame.pack(fill="x", padx=15, pady=(5, 10))
        
        link = row['link']
        youtube_btn = ttk.Button(
            button_frame, 
            text="🎬 Listen on YouTube", 
            command=lambda url=link: webbrowser.open(url),
            style="Accent.TButton"
        )
        youtube_btn.pack(side="right", ipadx=15, ipady=5)
    
    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")
    
    close_frame = ttk.Frame(rec_window, style="Rec.TFrame")
    close_frame.pack(fill="x", pady=15)
    
    close_btn = ttk.Button(
        close_frame,
        text="⬅ Back to Main Menu",
        command=rec_window.destroy,
        style="Primary.TButton"
    )
    close_btn.pack(ipadx=20, ipady=8)
    
    rec_window.update()

def get_recommendations():
    try:
        user_input, error_msg = validate_inputs()
        
        if error_msg:
            update_status(f"❌ {error_msg}")
            return
        update_status("🔄 Generating your personalized recommendations...")
        recs = recommend_songs(user_input, top_n=8)
        update_status("✅ Recommendations ready! Opening recommendations window...")
        
        show_recommendations_server(user_input, recs)
        
        root.after(2000, lambda: update_status("✨ Ready for new recommendations!"))
        
    except Exception as e:
        update_status(f"❌ Error: {str(e)}")

root = tk.Tk()
root.title("🎶 Smart Music Recommendation System")
root.geometry("800x650")
root.configure(bg=COLORS['background'])

# Create custom styles
style = ttk.Style()
style.configure("TFrame", background=COLORS['background'])
style.configure("TLabel", background=COLORS['background'], foreground=COLORS['text'])
style.configure("Card.TFrame", background=COLORS['card_bg'], relief="solid", borderwidth=1)
style.configure("Accent.TButton", background=COLORS['accent'], foreground="white", font=("Arial", 10, "bold"))
style.configure("Primary.TButton", background=COLORS['primary'], foreground="white", font=("Arial", 11, "bold"))
style.configure("Header.TLabel", background=COLORS['header_bg'], foreground="white", font=("Arial", 16, "bold"))
header_frame = ttk.Frame(root, style="TFrame")
header_frame.pack(fill="x", pady=10)

header_label = ttk.Label(header_frame, text="🎵 Music Recommendation System", 
                        style="Header.TLabel")
header_label.pack(fill="x", ipady=15)

subtitle_label = ttk.Label(header_frame, text="Discover your next favorite songs based on your music preferences", 
                          font=("Arial", 10), foreground="white", background=COLORS['header_bg'])
subtitle_label.pack(pady=(0, 10))

main_frame = ttk.Frame(root, style="TFrame")
main_frame.pack(fill="both", expand=True, padx=20, pady=10)

input_card = ttk.Frame(main_frame, style="Card.TFrame")
input_card.pack(fill="x", pady=10)

input_title = ttk.Label(input_card, text="🎛️ Enter Your Music Preferences", 
                       font=("Arial", 12, "bold"), foreground=COLORS['primary'],
                       background=COLORS['card_bg'])
input_title.pack(pady=15)

instruction_label = ttk.Label(input_card, text="Enter values between 0 and 1 for each feature:", 
                             font=("Arial", 9), foreground=COLORS['text'],
                             background=COLORS['card_bg'])
instruction_label.pack(pady=(0, 15))

input_frame = ttk.Frame(input_card, style="Card.TFrame")
input_frame.pack(pady=10, padx=20)

labels = ["Danceability", "Loudness", "Acousticness", "Instrumentalness",
          "Valence (Happy)", "Energy", "Sadness", "Feelings"]

danceability_var = tk.StringVar(value="0.5")
loudness_var = tk.StringVar(value="0.5")
acousticness_var = tk.StringVar(value="0.5")
instrumentalness_var = tk.StringVar(value="0.5")
valence_var = tk.StringVar(value="0.5")
energy_var = tk.StringVar(value="0.5")
sadness_var = tk.StringVar(value="0.5")
feelings_var = tk.StringVar(value="0.5")

vars_list = [danceability_var, loudness_var, acousticness_var,
             instrumentalness_var, valence_var, energy_var,
             sadness_var, feelings_var]
feature_descriptions = {
    "Danceability": "How suitable for dancing (0=Low, 1=High)",
    "Loudness": "Overall loudness (0=Quiet, 1=Loud)",
    "Acousticness": "Acoustic sound confidence (0=Electronic, 1=Acoustic)",
    "Instrumentalness": "Instrumental content (0=Vocals, 1=Instrumental)",
    "Valence (Happy)": "Musical positivity (0=Sad, 1=Happy)",
    "Energy": "Intensity and activity (0=Calm, 1=Energetic)",
    "Sadness": "Emotional sadness (0=Not sad, 1=Very sad)",
    "Feelings": "Overall emotional intensity (0=Neutral, 1=Emotional)"
}

for i, (label, var) in enumerate(zip(labels, vars_list)):
    row_frame = ttk.Frame(input_frame, style="Card.TFrame")
    row_frame.grid(row=i, column=0, columnspan=2, sticky="w", padx=5, pady=8)
  
    icon = "💃" if label == "Danceability" else \
           "🔊" if label == "Loudness" else \
           "🎸" if label == "Acousticness" else \
           "🎻" if label == "Instrumentalness" else \
           "😊" if "Valence" in label else \
           "⚡" if label == "Energy" else \
           "😢" if label == "Sadness" else \
           "❤️"
    label_widget = ttk.Label(row_frame, text=f"{icon} {label}", width=18, 
                           font=("Arial", 10, "bold"), background=COLORS['card_bg'])
    label_widget.pack(side="left")
    
    entry = ttk.Entry(row_frame, textvariable=var, width=8, font=("Arial", 10),
                     justify="center")
    entry.pack(side="left", padx=5)
    
    desc_label = ttk.Label(row_frame, text=feature_descriptions[label], 
                          font=("Arial", 8), foreground=COLORS['primary'],
                          background=COLORS['card_bg'])
    desc_label.pack(side="left", padx=10)

button_frame = ttk.Frame(main_frame, style="TFrame")
button_frame.pack(pady=20)

recommend_btn = ttk.Button(
    button_frame, 
    text="🎧 Get Music Recommendations", 
    command=get_recommendations,
    style="Primary.TButton"
)
recommend_btn.pack(ipadx=20, ipady=10)

status_var = tk.StringVar(value="🎵 Ready to discover your next favorite songs!")
status_bar = ttk.Label(root, textvariable=status_var, relief="sunken", 
                      font=("Arial", 9), foreground=COLORS['success'],
                      background=COLORS['card_bg'])
status_bar.pack(side="bottom", fill="x")

def update_status(message):
    status_var.set(message)
    root.update()

update_status("✨ Welcome! Adjust your music preferences and click the button to get recommendations")

root.mainloop()