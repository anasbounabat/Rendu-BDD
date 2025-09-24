from pymongo.mongo_client import MongoClient
from pymongo.server_api import ServerApi
import uuid
from datetime import datetime

# --- Connexion MongoDB Atlas ---
uri = "mongodb+srv://anasbounabatpro_db_user:igVKJklbKnkTykA7@clusterexo2.co4ndiq.mongodb.net/?retryWrites=true&w=majority&appName=Clusterexo2"
client = MongoClient(uri, server_api=ServerApi('1'))
db = client["ma_base"]
users = db["users"]
teams = db["teams"]
projects = db["projects"]

# --- CREATE ---
def create_item(table, item, created_by=None):
    now = datetime.utcnow()
    new_item = {**item, "pid": str(uuid.uuid4()), "created_at": now, "updated_at": now}
    if created_by:
        new_item["created_by"] = created_by
    return table.insert_one(new_item).inserted_id

def create_items(table, items, created_by=None):
    now = datetime.utcnow()
    docs = []
    for item in items:
        doc = {**item, "pid": str(uuid.uuid4()), "created_at": now, "updated_at": now}
        if created_by:
            doc["created_by"] = created_by
        docs.append(doc)
    return table.insert_many(docs).inserted_ids

# --- UPDATE ---
def _build_update_document(data, updated_by=None):
    doc = {**data, "updated_at": datetime.utcnow()}
    if updated_by:
        doc["updated_by"] = updated_by
    return {"$set": doc}

def update_item_by_pid(table, pid, data, updated_by=None):
    return table.update_one({"pid": pid}, _build_update_document(data, updated_by))

def update_items_by_attr(table, attrs, data, updated_by=None):
    return table.update_many(attrs, _build_update_document(data, updated_by))

def update_items_by_pids(table, pids, data, updated_by=None):
    return table.update_many({"pid":{"$in":list(pids)}}, _build_update_document(data, updated_by))

def update_item_by_attr(table, attrs, data, updated_by=None):
    return table.update_one(attrs, _build_update_document(data, updated_by))

# --- GET simples ---
def get_item_by_pid(table, pid, fields=None, pipeline=None):
    proj=None
    if fields is None:
        proj={"pid":1}
    elif fields!=[]:
        proj={f:1 for f in fields}; proj["pid"]=1
    if pipeline:
        return list(table.aggregate(pipeline))
    return table.find_one({"pid": pid}, proj)

def get_item_by_attr(table, attrs, fields=None, pipeline=None):
    proj=None
    if fields is None:
        proj={"pid":1}
    elif fields!=[]:
        proj={f:1 for f in fields}; proj["pid"]=1
    if pipeline:
        return list(table.aggregate(pipeline))
    return table.find_one(attrs, proj)

# --- DELETE ---
def delete_item_by_pid(table, pid):
    return table.delete_one({"pid": pid}).deleted_count

def delete_items_by_attr(table, attrs):
    return table.delete_many(attrs).deleted_count

def delete_items_by_pids(table, pids):
    return table.delete_many({"pid":{"$in":list(pids)}}).deleted_count

def delete_item_by_attr(table, attrs):
    return table.delete_one(attrs).deleted_count

# --- ARRAY helpers corrigés ---
def array_push_item_by_pid(table, pid, array, new_item, updated_by=None):
    update_doc = {"$push": {array: new_item}}
    update_doc["$set"] = {"updated_at": datetime.utcnow()}
    if updated_by:
        update_doc["$set"]["updated_by"] = updated_by
    return table.update_one({"pid": pid}, update_doc)

def array_pull_item_by_pid(table, pid, array, item_attr, updated_by=None):
    update_doc = {"$pull": {array: item_attr}}
    update_doc["$set"] = {"updated_at": datetime.utcnow()}
    if updated_by:
        update_doc["$set"]["updated_by"] = updated_by
    return table.update_one({"pid": pid}, update_doc)

def array_push_item_by_attr(table, attrs, array, new_item, updated_by=None):
    update_doc = {"$push": {array: new_item}}
    update_doc["$set"] = {"updated_at": datetime.utcnow()}
    if updated_by:
        update_doc["$set"]["updated_by"] = updated_by
    return table.update_many(attrs, update_doc)

def array_pull_item_by_attr(table, attrs, array, item_attr, updated_by=None):
    update_doc = {"$pull": {array: item_attr}}
    update_doc["$set"] = {"updated_at": datetime.utcnow()}
    if updated_by:
        update_doc["$set"]["updated_by"] = updated_by
    return table.update_many(attrs, update_doc)

# --- GET avancé ---
def get_items(table, attrs={}, fields=None, sort=None, skip=0, limit=None, return_stats=False, pipeline=None):
    proj=None
    if fields is None:
        proj={"pid":1}
    elif fields!=[]:
        proj={f:1 for f in fields}; proj["pid"]=1
    if pipeline:
        items=list(table.aggregate(pipeline))
    else:
        cursor=table.find(attrs,proj)
        if sort: cursor=cursor.sort(sort)
        if skip: cursor=cursor.skip(skip)
        if limit: cursor=cursor.limit(limit)
        items=list(cursor)
    stats={}
    if return_stats:
        total=table.count_documents(attrs)
        pages=(total+(limit-1))//limit if limit else 1
        stats={"itemsCount":len(items),"totalCount":total,"pagesCount":pages,"firstIndexReturned":skip+1 if skip else 1}
        return items, stats
    return items


