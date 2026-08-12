from typing import Any


def read_hub_data(data: str) -> dict[str, Any]:
    if not data:
        raise ValueError("Missing data for hub")
    lst = data.strip().split(' ')
    if len(lst) < 3:
        raise ValueError("Hub definition is incomplete.")
    hub = {}
    hub['name'] = lst[0]
    hub['x'] = lst[1]
    hub['y'] = lst[2]
    if len(lst) > 3:
        lst[3] = lst[3].strip('[')
        lst[-1] = lst[-1].strip(']')
        for i in range(3, len(lst)):
            spec = lst[i].split('=')
            hub[spec[0]] = spec[1]
    return hub


def read_connection_data(data: str) -> dict[str, str]:
    if not data:
        raise ValueError("Missing data for connection")
    conn = {}
    all_info = data.strip().split(' ')
    first_info = all_info[0].split('-')
    conn['hub1'] = first_info[0]
    conn['hub2'] = first_info[1]
    if len(all_info) > 1:
        second_info = all_info[1].strip('[').strip(']').split('=')
        if second_info[0] != 'max_link_capacity':
            raise ValueError(f"Unkown parameter for connection: {data}")
        else:
            conn['max_link_capacity'] = second_info[1]
    return conn


def read_map(file: str) -> dict[str, Any]:
    d: dict[str, Any] = {}
    hubs:list[dict[str, str]] = []
    conns: list[str] = []
    with open(file, 'r') as f:
        line = f.readline()
        while line != '':
            if line.startswith('#') or line.startswith('\n'):
                line = f.readline()
                continue
            keyval = line.split(':')
            if len(keyval) != 2:
                raise ValueError("Line must be formated the following way: <text>: <text>")
            else:
                if keyval[0].strip() == 'nb_drones':
                    d['nb_drones'] = keyval[1].strip()
                elif keyval[0].strip() == 'start_hub':
                    d['start_hub'] = read_hub_data(keyval[1])
                elif keyval[0].strip() == 'end_hub':
                    d['end_hub'] = read_hub_data(keyval[1])
                elif keyval[0].strip() == 'hub':
                    hubs.append(read_hub_data(keyval[1]))
                elif keyval[0].strip() == 'connection':
                    conns.append(read_connection_data(keyval[1]))
                else:
                    raise ValueError(f"Object {keyval[0]} not recognized")
            line = f.readline()
    d['hubs'] = hubs
    d['connections'] = conns
    return d
