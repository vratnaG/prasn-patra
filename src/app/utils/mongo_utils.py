from bson import ObjectId
def convert_dict_to_update(dictionary, roots=None, return_dict=None):
    """
    :param dictionary: dictionary with update parameters
    :param roots: roots of nested documents - used for recursion
    :param return_dict: used for recursion
    :return: new dict
    """
    if return_dict is None:
        return_dict = {}
    if roots is None:
        roots = []

    for key, value in dictionary.items():
        if isinstance(value, dict):
            roots.append(key)
            convert_dict_to_update(value, roots=roots, return_dict=return_dict)
            roots.remove(key)  # go one level down in the recursion
        else:
            if roots:
                set_key_name = 'set__{roots}__{key}'.format(
                    roots='__'.join(roots), key=key)
            else:
                set_key_name = 'set__{key}'.format(key=key)
            return_dict[set_key_name] = value

    return return_dict


def refactor_object_id(doc):
    if "_id" in doc:
        doc["id"] = doc["_id"]
        del doc["_id"]
    for key in doc:
        print(type(doc[key]))
        if type(doc[key]) == ObjectId:
            doc[key] = str(doc[key])
    return doc