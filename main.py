from pymongo.mongo_client import MongoClient
from pymongo.server_api import ServerApi
from datetime import datetime

uri = "mongodb+srv://anasbounabat_db_user:anas2004@cluster0.vcq3dkb.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0"
client = MongoClient(uri, server_api=ServerApi('1'))

try:
    client.admin.command('ping')
    print("Connexion réussie !")
except Exception as e:
    print("Erreur :", e)


db = client.sample_mflix
movies = db.movies
comments = db.comments
users = db.users

# Q1 - Films de 1999
films_1999 = movies.find({"year": 1999}, {"title": 1, "year": 1, "_id": 0})
print(".............................................Q1.............................................")
print("Films de 1999 :")
for f in films_1999:
    print(f["title"], f["year"])

# Q2 - Films Comedy
comedies = movies.find({"genres": "Comedy"}, {"title": 1, "year": 1, "_id": 0})
print("\n.............................................Q2.............................................")
print("Films Comedy :")
for f in comedies:
    print(f["title"], f["year"])

# Q3 - Film exact "The Matrix"
matrix = movies.find({"title": "The Matrix"}, {"title": 1, "year": 1, "_id": 0})
print("\n.............................................Q3.............................................")
print("Film The Matrix :")
for f in matrix:
    print(f["title"], f["year"])

# Q4 - Films runtime > 120 min
longs = movies.find({"runtime": {"$gt": 120}}, {"title": 1, "year": 1, "_id": 0})
print("\n.............................................Q4.............................................")
print("Films avec runtime > 120 min :")
for f in longs:
    print(f["title"], f["year"])

# Q5 - Tous les titres et années
titres_annee = movies.find({}, {"title": 1, "year": 1, "_id": 0})
print("\n.............................................Q5.............................................")
print("Tous les titres et années :")
for f in titres_annee:
    print(f["title"], f["year"])

# Q6 - Films avec IMDb > 8
imdb_sup8 = movies.find({"imdb.rating": {"$gt": 8}}, {"title": 1, "year": 1, "_id": 0})
print("\n.............................................Q6.............................................")
print("Films avec IMDb > 8 :")
for f in imdb_sup8:
    print(f["title"], f["year"])

# Q7 - Films entre 1990 et 2000
films_90_2000 = movies.find({"year": {"$gte": 1990, "$lte": 2000}}, {"title": 1, "year": 1, "_id": 0})
print("\n.............................................Q7.............................................")
print("Films entre 1990 et 2000 :")
for f in films_90_2000:
    print(f["title"], f["year"])

# Q8 - Films Action + Sci-Fi
action_scifi = movies.find({"genres": {"$all": ["Action", "Sci-Fi"]}}, {"title": 1, "year": 1, "_id": 0})
print("\n.............................................Q8.............................................")
print("Films Action + Sci-Fi :")
for f in action_scifi:
    print(f["title"], f["year"])

# Q9 - Films avec Tom Hanks
tom_hanks = movies.find({"cast": "Tom Hanks"}, {"title": 1, "year": 1, "_id": 0})
print("\n.............................................Q9.............................................")
print("Films avec Tom Hanks :")
for f in tom_hanks:
    print(f["title"], f["year"])

# Q10 - Films avec 'space' dans le plot
plot_space = movies.find({"plot": {"$regex": "space", "$options": "i"}}, {"title": 1, "year": 1, "_id": 0})
print("\n.............................................Q10.............................................")
print("Films avec 'space' dans le plot :")
for f in plot_space:
    print(f["title"], f["year"])
# Q11 - Top 10 films IMDb
top_imdb = movies.find({}, {"title":1,"year":1,"imdb.rating":1,"_id":0}).sort("imdb.rating",-1).limit(10)
print("\n.............................................Q11.............................................")
print("Top 10 films IMDb :")
for f in top_imdb:
    print(f"{f['title']} ({f['year']}) - IMDb: {f.get('imdb',{}).get('rating','N/A')}")

# Q12 - 5 films les plus récents
recent = movies.find({}, {"title":1,"year":1,"_id":0}).sort("year",-1).limit(5)
print("\n.............................................Q12.............................................")
print("5 films les plus récents :")
for f in recent:
    print(f"{f['title']} ({f['year']})")

# Q13 - Comédies avec le plus long runtime
comedy_long = movies.find({"genres":"Comedy"}, {"title":1,"year":1,"runtime":1,"_id":0}).sort("runtime",-1).limit(5)
print("\n.............................................Q13.............................................")
print("Comédies avec le plus long runtime :")
for f in comedy_long:
    print(f"{f['title']} ({f['year']}) - Runtime: {f.get('runtime','N/A')} min")

# Q14 - Nombre de films par genre
pipeline_genre_count = [
    {"$unwind":"$genres"},
    {"$group":{"_id":"$genres","total":{"$sum":1}}},
    {"$sort":{"total":-1}}
]
print("\n.............................................Q14.............................................")
print("Nombre de films par genre :")
for g in movies.aggregate(pipeline_genre_count):
    print(f"{g['_id']}: {g['total']} films")

# Q15 - Note moyenne IMDb par genre
pipeline_avg_rating = [
    {"$unwind":"$genres"},
    {"$group":{"_id":"$genres","avgRating":{"$avg":"$imdb.rating"}}},
    {"$sort":{"avgRating":-1}}
]
print("\n.............................................Q15.............................................")
print("Note moyenne IMDb par genre :")
for g in movies.aggregate(pipeline_avg_rating):
    print(f"{g['_id']}: {g['avgRating']:.2f}")

# Q16 - Acteurs les plus fréquents
pipeline_cast = [
    {"$unwind":"$cast"},
    {"$group":{"_id":"$cast","count":{"$sum":1}}},
    {"$sort":{"count":-1}},
    {"$limit":10}
]
print("\n.............................................Q16.............................................")
print("Acteurs les plus fréquents :")
for a in movies.aggregate(pipeline_cast):
    print(f"{a['_id']}: {a['count']} films")

# Q17 - Nombre de commentaires par film
pipeline_comments = [
    {"$group":{"_id":"$movie_id","comments":{"$sum":1}}},
    {"$sort":{"comments":-1}},
    {"$limit":10}
]
print("\n.............................................Q17.............................................")
print("Nombre de commentaires par film (Top 10) :")
for c in comments.aggregate(pipeline_comments):
    print(f"Film ID {c['_id']}: {c['comments']} commentaires")

# Q18 - Film avec le plus grand nombre de votes IMDb
top_votes = movies.find({}, {"title":1,"year":1,"imdb.votes":1,"_id":0}).sort("imdb.votes",-1).limit(1)
print("\n.............................................Q18.............................................")
print("Film avec le plus grand nombre de votes IMDb :")
for f in top_votes:
    print(f"{f['title']} ({f['year']}) - Votes: {f.get('imdb',{}).get('votes','N/A')}")

# Q19 - Liste des 10 premiers films avec leurs commentaires
pipeline_lookup_comments = [
    {"$lookup": {
        "from": "comments",       
        "localField": "_id",      
        "foreignField": "movie_id",
        "as": "comments_list"
    }},
    {"$limit": 10}  
]

print("\n.............................................Q19.............................................")
for f in movies.aggregate(pipeline_lookup_comments):
    print(f"{f.get('title','?')} ({f.get('year','?')}) - {len(f['comments_list'])} commentaires")

# Q20 - Films avec au moins un commentaire posté après 2020
# Optimized: First filter comments by date, then lookup movies
pipeline_comments_2020 = [
    {"$match": {
        "date": {"$gt": datetime(2020, 1, 1)}  # Use proper datetime object
    }},
    {"$group": {
        "_id": "$movie_id",
        "comment_count": {"$sum": 1}
    }},
    {"$lookup": {
        "from": "movies",
        "localField": "_id",
        "foreignField": "_id",
        "as": "movie_info"
    }},
    {"$unwind": "$movie_info"},
    {"$limit": 10}
]

print("\n.............................................Q20.............................................")
try:
    for f in comments.aggregate(pipeline_comments_2020):
        movie = f['movie_info']
        print(f"{movie.get('title','?')} ({movie.get('year','?')}) - {f['comment_count']} commentaires depuis 2020")
except Exception as e:
    print(f"Erreur dans Q20: {e}")
    # Fallback: simpler query without date filtering
    pipeline_simple = [
        {"$group": {"_id": "$movie_id", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
        {"$limit": 5}
    ]
    print("Utilisation d'une requête simplifiée:")
    for f in comments.aggregate(pipeline_simple):
        print(f"Film ID {f['_id']}: {f['count']} commentaires")


# Q21 - Nombre de commentaires par utilisateur
pipeline_comments_user = [
    {"$group": {
        "_id": "$email",       
        "comments": {"$sum": 1}  
    }},
    {"$sort": {"comments": -1}},  
    {"$limit": 10}                 
]
print("\n.............................................Q21.............................................")
for u in comments.aggregate(pipeline_comments_user):
    print(f"{u['_id']}: {u['comments']} commentaires")