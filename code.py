import pandas as pd
import ast
from collections import Counter

df=pd.read_csv(r'C:\\Users\\Dell\\OneDrive\\Desktop\\assigment\\imdb_data (1).csv')



#Which movie made the highest profit? Who were its producer and director? Identify the actors in that film.
df['profit'] = df['revenue'] - df['budget']
idx = df['profit'].idxmax()

highest_profit_movie = df.loc[idx]

highest_profit_movie['production_companies'] = ast.literal_eval(
    highest_profit_movie['production_companies']
)

highest_profit_movie['cast'] = ast.literal_eval(
    highest_profit_movie['cast']
)

highest_profit_movie['crew'] = ast.literal_eval(
    highest_profit_movie['crew']
)

producers = [
    company['name']
    for company in highest_profit_movie['production_companies']
]

director = None

for person in highest_profit_movie['crew']:
    if person['job'] == 'Director':
        director = person['name']
        break
actors = [
    actor['name']
    for actor in highest_profit_movie['cast'][:5]
]

print("Movie with Highest Profit:", highest_profit_movie['title'])
print("Profit:", highest_profit_movie['profit'])
print("Producer(s):", producers)
print("Director:", director)
print("Actors:", actors)


#This data has information about movies made in different languages. Which language has the highest average ROI (return on investment)?
df = df[df['budget'] > 0]
df['ROI'] = df['profit'] / df['budget']
roi_language = df.groupby('original_language')['ROI'].mean()
highest_rl = roi_language.idxmax()
highest_rv = roi_language.max()

print("Language with highest average ROI:", highest_rl)
print("Average ROI:", highest_rv)


#Find out the unique genres of movies in this dataset.
all_genres = set()
for genre_list in df['genres']:

    # skip NaN
    if pd.isna(genre_list):
        continue

    # convert ONLY if string
    if isinstance(genre_list, str):
        genre_list = ast.literal_eval(genre_list)

    # now safely iterate
    for genre in genre_list:
        all_genres.add(genre['name'])

print("Unique Genres:")
print(all_genres)


#Make a table of all the producers and directors of each movie. Find the top 3 producers who have produced movies with the highest average RoI?
def safe_convert(x):
    if pd.isna(x):
        return []
    if isinstance(x, str):
        return ast.literal_eval(x)
    return x


df['production_companies'] = df['production_companies'].apply(safe_convert)

producer_rows = []

for _, row in df.iterrows():

    movie_roi = row['ROI']

    for company in row['production_companies']:
        producer_rows.append({
            'producer': company['name'],
            'ROI': movie_roi
        })


producer_df = pd.DataFrame(producer_rows)

top_producers = (
    producer_df
    .groupby('producer')['ROI']
    .mean()
    .sort_values(ascending=False)
    .head(3)
)

print("Top 3 Producers with Highest Average ROI:")
print(top_producers)

#Which actor has acted in the most number of movies? Deep dive into the movies, genres and profits corresponding to this actor.
actor_list = []

for cast in df['cast']:

    if pd.isna(cast):
        continue

    if isinstance(cast, str):
        cast = ast.literal_eval(cast)

    for actor in cast:
        actor_list.append(actor['name'])
actor_count = Counter(actor_list)

most_common_actor = actor_count.most_common(1)[0]

print("Actor with most movies:", most_common_actor[0])
print("Number of movies:", most_common_actor[1])
top_actor = most_common_actor[0]
actor_movies = []

for index, row in df.iterrows():

    cast = row['cast']

    if pd.isna(cast):
        continue

    if isinstance(cast, str):
        cast = ast.literal_eval(cast)

    actors = [a['name'] for a in cast]

    if top_actor in actors:
        actor_movies.append(row)
actor_movies_df = pd.DataFrame(actor_movies)
print(actor_movies_df[['title','profit']])
all_genres = set()

for genres in actor_movies_df['genres']:

    if pd.isna(genres):
        continue

    if isinstance(genres, str):
        genres = ast.literal_eval(genres)

    for g in genres:
        all_genres.add(g['name'])

print("Genres acted in:", all_genres)


#Top 3 directors prefer which actors the most?
def safe_convert(x):
    if pd.isna(x):
        return []
    if isinstance(x, str):
        return ast.literal_eval(x)
    return x

df['crew'] = df['crew'].apply(safe_convert)
df['cast'] = df['cast'].apply(safe_convert)

df['director'] = df['crew'].apply(
    lambda crew: next(
        (member['name'] for member in crew if member['job'] == 'Director'),
        None
    )
)
top_directors = df['director'].value_counts().head(3).index

print("Top 3 Directors:")
print(top_directors)
for director in top_directors:

    director_movies = df[df['director'] == director]

    actor_list = []

    for cast in director_movies['cast']:
        for actor in cast:
            actor_list.append(actor['name'])

    actor_count = Counter(actor_list)

    favourite_actor = actor_count.most_common(1)[0]

    print("\nDirector:", director)
    print("Preferred Actor:", favourite_actor[0])
    print("Movies Together:", favourite_actor[1])
