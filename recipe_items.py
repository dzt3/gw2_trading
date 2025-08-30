import requests
import json
import networkx

# %% materials
root_url = r'https://api.guildwars2.com/v2'

def get_items():
    material_category_url = f'{root_url}/materials'
    response = requests.get(material_category_url)

    materials_category = json.loads(response.text)
    for material_category_id in materials_category:
        print(f"checking material ID: {material_category_id}")
        materials_url = material_category_url + '/' + str(material_category_id)
        response = requests.get(materials_url)
        materials = json.loads(response.text)
        # print(f"{materials['id']}: {materials['name']}")
        for item_id in materials['items']:
            item_url = f"{root_url}/items/{item_id}"
            print(item_url)
            response = requests.get(item_url)
            item = json.loads(response.text)
            print(item)


def gw2_list(category, ids: list[int]=None):
    gw2_url = f"{root_url}/{category}"
    if ids != None:
        # my_list = filter(lambda x: str(x), ids)
        gw2_url = "{}?ids={}".format(gw2_url, ','.join(str(x) for x in ids))
    response = requests.get(gw2_url)
    response_list = json.loads(response.text)
    return response_list

if __name__ == '__main__':
    recipe_dict = {}
    item_dict = {}
    ingredients_list = []

    recipe_list = gw2_list('recipes')
    # print(recipe_list)
    # split into chunks of 200 IDs
    recipe_chunks = [recipe_list[x:x+200] for x in range(0, len(recipe_list), 200)]
    for a_recipe_chunk in recipe_chunks:
        recipe_list_detail = gw2_list('recipes', a_recipe_chunk)
        output_item_id_list = [x['output_item_id'] for x in recipe_list_detail]
        #print(output_item_id_list)
        output_item_detail = gw2_list('items', output_item_id_list)
        print(output_item_detail)
        # convert item list to dictionary
        for an_item in output_item_detail:
            item_dict[an_item['id']] = an_item

        # Store recipe list into dictionary
        for a_recipe in recipe_list_detail:
            recipe_dict[a_recipe['id']] = a_recipe
            recipe_dict[a_recipe['id']]['output_item_details'] = item_dict[recipe_dict[a_recipe['id']]['output_item_id']]

            # append item id of ingredients
            ingredients_list.extend([x['item_id'] for x in a_recipe['ingredients']])

        ingredients_chunks = [ingredients_list[x:x+200] for x in range(0, len(ingredients_list), 200)]
        for a_ingredients_chunk in ingredients_chunks:
            a_ingredients_chunk_details = gw2_list('items', a_ingredients_chunk)
            for an_item in a_ingredients_chunk_details:
                item_dict[an_item['id']] = an_item

        # fill out ingredients details
        for a_recipe in recipe_list_detail:
            for an_item in recipe_dict[a_recipe['id']]['ingredients']:
                an_item['item_details'] = item_dict[an_item['item_id']]

        for x in recipe_dict:
            print(json.dumps(recipe_dict[x], indent=4))

        # TODO: instead of storing recipe ID in recipe_dict, i should make another dict that stores output item ID as its key
        # TODO: maybe i should store items in a graph structure for easier traversal of required items in recipe.

        # print(ingredients_list)
        break