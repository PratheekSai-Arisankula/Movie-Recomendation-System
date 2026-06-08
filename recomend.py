import time
import pandas as pd
from textblob import TextBlob
from colorama import init, Fore

init(autoreset=True)

try:
    movies_data = pd.read_csv("imdb_top_1000.csv")
except FileNotFoundError:
    print(Fore.RED + "Error: Required file 'imdb_top_1000.csv' is missing.")
    raise SystemExit

movie_genres = sorted({
    genre.strip()
    for genre_list in movies_data["Genre"].dropna().str.split(", ")
    for genre in genre_list
})

def loading_effect():
    for _ in range(3):
        print(Fore.MAGENTA + "•", end="", flush=True)
        time.sleep(0.5)

def mood_label(score):
    if score > 0:
        return "Happy 😊"
    elif score < 0:
        return "Sad 😟"
    return "Balanced 😐"

def suggest_movies(selected_genre=None, user_mood=None, min_score=None, count=5):
    filtered_movies = movies_data

    if selected_genre:
        filtered_movies = filtered_movies[
            filtered_movies["Genre"].str.contains(selected_genre, case=False, na=False)
        ]

    if min_score is not None:
        filtered_movies = filtered_movies[
            filtered_movies["IMDB_Rating"] >= min_score
        ]

    if filtered_movies.empty:
        return "No matching movies were found."

    shuffled_movies = filtered_movies.sample(frac=1).reset_index(drop=True)
    suggestions = []
    mood_filter_enabled = bool(user_mood)

    for _, movie in shuffled_movies.iterrows():
        summary = movie.get("Overview")

        if pd.isna(summary):
            continue

        sentiment_score = TextBlob(summary).sentiment.polarity

        if not mood_filter_enabled or sentiment_score >= 0:
            suggestions.append((movie["Series_Title"], sentiment_score))

        if len(suggestions) == count:
            break

    return suggestions if suggestions else "No matching movies were found."

def print_suggestions(movie_list, username):
    print(Fore.BLUE + f"\n🎬 Movie suggestions specially picked for {username}:\n")

    for number, (title, sentiment_score) in enumerate(movie_list, 1):
        print(
            f"{Fore.CYAN}{number}. 🍿 {title} "
            f"(Mood Score: {sentiment_score:.2f}, {mood_label(sentiment_score)})"
        )

def choose_genre():
    print(Fore.GREEN + "\nAvailable Movie Categories:\n")

    for index, genre in enumerate(movie_genres, 1):
        print(Fore.CYAN + f"{index}. {genre}")

    while True:
        choice = input(Fore.YELLOW + "\nChoose a genre by number or name: ").strip()

        if choice.isdigit():
            genre_index = int(choice)

            if 1 <= genre_index <= len(movie_genres):
                return movie_genres[genre_index - 1]

        formatted_choice = choice.title()

        if formatted_choice in movie_genres:
            return formatted_choice

        print(Fore.RED + "Invalid genre. Please try again.")

def choose_rating():
    while True:
        value = input(Fore.YELLOW + "Enter minimum IMDb rating from 7.6 to 9.3, or type 'skip': ").strip()

        if value.lower() == "skip":
            return None

        try:
            rating_value = float(value)

            if 7.6 <= rating_value <= 9.3:
                return rating_value

            print(Fore.RED + "Rating must be between 7.6 and 9.3.")
        except ValueError:
            print(Fore.RED + "Please enter a valid rating.")

print(Fore.MAGENTA + "🍿 Welcome to CineMate, your movie recommendation assistant!\n")

username = input(Fore.YELLOW + "Enter your name: ").strip()

print(Fore.GREEN + f"\nHello {username}, let's find a movie you'll enjoy!\n")

chosen_genre = choose_genre()

current_mood = input(Fore.YELLOW + "\nDescribe your current mood: ").strip()

print(Fore.BLUE + "\nUnderstanding your mood", end="", flush=True)
loading_effect()

mood_score = TextBlob(current_mood).sentiment.polarity
detected_mood = mood_label(mood_score)

print(Fore.GREEN + f"\n\nDetected mood: {detected_mood} (Score: {mood_score:.2f})\n")

minimum_rating = choose_rating()

print(Fore.BLUE + f"\nSearching movies for {username}", end="", flush=True)
loading_effect()

recommendations = suggest_movies(
    selected_genre=chosen_genre,
    user_mood=current_mood,
    min_score=minimum_rating,
    count=5
)

if isinstance(recommendations, str):
    print(Fore.RED + recommendations)
else:
    print_suggestions(recommendations, username)

while True:
    again = input(Fore.YELLOW + "\nDo you want more movie suggestions? (yes/no): ").strip().lower()

    if again == "no":
        print(Fore.GREEN + f"\nEnjoy watching, {username}! 🎥✨")
        break

    elif again == "yes":
        recommendations = suggest_movies(
            selected_genre=chosen_genre,
            user_mood=current_mood,
            min_score=minimum_rating,
            count=5
        )

        if isinstance(recommendations, str):
            print(Fore.RED + recommendations)
        else:
            print_suggestions(recommendations, username)

    else:
        print(Fore.RED + "Please type either yes or no.")