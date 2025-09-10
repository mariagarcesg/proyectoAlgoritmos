import json
import os
import time
from datetime import datetime
from abc import ABC, abstractmethod
from typing import List, Dict, Optional, Tuple, Any

# ==================== MÓDULO 4: SISTEMA DE REGISTRO DE ERRORES ====================
class ErrorLogNode:
    def __init__(self, timestamp: str, error_type: str, message: str, command: str = ""):
        self.timestamp = timestamp
        self.error_type = error_type
        self.message = message
        self.command = command
        self.next = None

class ErrorLogQueue:
    def __init__(self):
        self.front = None
        self.rear = None
        self.size = 0
    
    def enqueue(self, timestamp: str, error_type: str, message: str, command: str = ""):
        new_node = ErrorLogNode(timestamp, error_type, message, command)
        if self.rear is None:
            self.front = self.rear = new_node
        else:
            self.rear.next = new_node
            self.rear = new_node
        self.size += 1
    
    def dequeue(self):
        if self.front is None:
            return None
        temp = self.front
        self.front = self.front.next
        if self.front is None:
            self.rear = None
        self.size -= 1
        return temp
    
    def get_logs(self, n: int = None):
        logs = []
        current = self.front
        count = 0
        while current and (n is None or count < n):
            logs.append({
                "timestamp": current.timestamp,
                "error_type": current.error_type,
                "message": current.message,
                "command": current.command
            })
            current = current.next
            count += 1
        return logs

# ==================== MÓDULO 1: ÁRBOL AVL PARA TABLA DE RUTAS ====================
class AVLNode:
    def __init__(self, prefix: str, mask: str, next_hop: str, metric: int = 1):
        self.prefix = prefix
        self.mask = mask
        self.next_hop = next_hop
        self.metric = metric
        self.left = None
        self.right = None
        self.height = 1

class AVLTree:
    def __init__(self, error_log: ErrorLogQueue):
        self.root = None
        self.error_log = error_log
        self.rotation_stats = {"LL": 0, "LR": 0, "RL": 0, "RR": 0}
    
    def get_height(self, node: AVLNode) -> int:
        if not node:
            return 0
        return node.height
    
    def get_balance(self, node: AVLNode) -> int:
        if not node:
            return 0
        return self.get_height(node.left) - self.get_height(node.right)
    
    def right_rotate(self, y: AVLNode) -> AVLNode:
        x = y.left
        T2 = x.right
        
        x.right = y
        y.left = T2
        
        y.height = 1 + max(self.get_height(y.left), self.get_height(y.right))
        x.height = 1 + max(self.get_height(x.left), self.get_height(x.right))
        
        self.rotation_stats["RR"] += 1
        return x
    
    def left_rotate(self, x: AVLNode) -> AVLNode:
        y = x.right
        T2 = y.left
        
        y.left = x
        x.right = T2
        
        x.height = 1 + max(self.get_height(x.left), self.get_height(x.right))
        y.height = 1 + max(self.get_height(y.left), self.get_height(y.right))
        
        self.rotation_stats["LL"] += 1
        return y
    
    def insert(self, node: AVLNode, prefix: str, mask: str, next_hop: str, metric: int) -> AVLNode:
        if not node:
            return AVLNode(prefix, mask, next_hop, metric)
        
        # Comparar por prefijo y luego por métrica
        if prefix < node.prefix or (prefix == node.prefix and metric < node.metric):
            node.left = self.insert(node.left, prefix, mask, next_hop, metric)
        else:
            node.right = self.insert(node.right, prefix, mask, next_hop, metric)
        
        node.height = 1 + max(self.get_height(node.left), self.get_height(node.right))
        balance = self.get_balance(node)
        
        # Casos de desbalance
        # Left Left
        if balance > 1 and (prefix < node.left.prefix or (prefix == node.left.prefix and metric < node.left.metric)):
            return self.right_rotate(node)
        
        # Right Right
        if balance < -1 and (prefix > node.right.prefix or (prefix == node.right.prefix and metric > node.right.metric)):
            return self.left_rotate(node)
        
        # Left Right
        if balance > 1 and (prefix > node.left.prefix or (prefix == node.left.prefix and metric > node.left.metric)):
            node.left = self.left_rotate(node.left)
            self.rotation_stats["LR"] += 1
            return self.right_rotate(node)
        
        # Right Left
        if balance < -1 and (prefix < node.right.prefix or (prefix == node.right.prefix and metric < node.right.metric)):
            node.right = self.right_rotate(node.right)
            self.rotation_stats["RL"] += 1
            return self.left_rotate(node)
        
        return node
    
    def add_route(self, prefix: str, mask: str, next_hop: str, metric: int = 1):
        try:
            self.root = self.insert(self.root, prefix, mask, next_hop, metric)
        except Exception as e:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            self.error_log.enqueue(timestamp, "AVLInsertError", str(e), f"ip route add {prefix} {mask} via {next_hop} metric {metric}")
    
    def find_min(self, node: AVLNode) -> AVLNode:
        current = node
        while current.left:
            current = current.left
        return current
    
    def delete(self, node: AVLNode, prefix: str, mask: str) -> AVLNode:
        if not node:
            return node
        
        if prefix < node.prefix:
            node.left = self.delete(node.left, prefix, mask)
        elif prefix > node.prefix:
            node.right = self.delete(node.right, prefix, mask)
        else:
            if node.mask != mask:
                node.right = self.delete(node.right, prefix, mask)
            else:
                if node.left is None:
                    return node.right
                elif node.right is None:
                    return node.left
                
                temp = self.find_min(node.right)
                node.prefix = temp.prefix
                node.mask = temp.mask
                node.next_hop = temp.next_hop
                node.metric = temp.metric
                node.right = self.delete(node.right, temp.prefix, temp.mask)
        
        if node is None:
            return node
        
        node.height = 1 + max(self.get_height(node.left), self.get_height(node.right))
        balance = self.get_balance(node)
        
        # Rebalancear el árbol
        # Left Left
        if balance > 1 and self.get_balance(node.left) >= 0:
            return self.right_rotate(node)
        
        # Left Right
        if balance > 1 and self.get_balance(node.left) < 0:
            node.left = self.left_rotate(node.left)
            self.rotation_stats["LR"] += 1
            return self.right_rotate(node)
        
        # Right Right
        if balance < -1 and self.get_balance(node.right) <= 0:
            return self.left_rotate(node)
        
        # Right Left
        if balance < -1 and self.get_balance(node.right) > 0:
            node.right = self.right_rotate(node.right)
            self.rotation_stats["RL"] += 1
            return self.left_rotate(node)
        
        return node
    
    def delete_route(self, prefix: str, mask: str):
        try:
            self.root = self.delete(self.root, prefix, mask)
        except Exception as e:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            self.error_log.enqueue(timestamp, "AVLDeleteError", str(e), f"ip route del {prefix} {mask}")
    
    def lookup(self, dest_ip: str) -> Optional[AVLNode]:
        def ip_to_binary(ip: str) -> str:
            return ''.join([bin(int(x) + 256)[3:] for x in ip.split('.')])
        
        def apply_mask(ip: str, mask: str) -> str:
            ip_bin = ip_to_binary(ip)
            mask_bits = int(mask.split('/')[-1]) if '/' in mask else 32
            return ip_bin[:mask_bits]
        
        def longest_prefix_match(node: AVLNode, target_bin: str, best_match: Optional[AVLNode]) -> Optional[AVLNode]:
            if not node:
                return best_match
            
            node_prefix_bin = apply_mask(node.prefix, node.mask)
            target_prefix = target_bin[:len(node_prefix_bin)]
            
            if node_prefix_bin == target_prefix:
                if best_match is None or len(node_prefix_bin) > len(apply_mask(best_match.prefix, best_match.mask)):
                    best_match = node
            
            if target_bin < node_prefix_bin:
                return longest_prefix_match(node.left, target_bin, best_match)
            else:
                return longest_prefix_match(node.right, target_bin, best_match)
        
        try:
            dest_bin = ip_to_binary(dest_ip)
            return longest_prefix_match(self.root, dest_bin, None)
        except Exception as e:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            self.error_log.enqueue(timestamp, "AVLLookupError", str(e), f"lookup {dest_ip}")
            return None
    
    def in_order_traversal(self, node: AVLNode, result: List[Dict]) -> None:
        if node:
            self.in_order_traversal(node.left, result)
            result.append({
                "prefix": node.prefix,
                "mask": node.mask,
                "next_hop": node.next_hop,
                "metric": node.metric
            })
            self.in_order_traversal(node.right, result)
    
    def get_routes(self) -> List[Dict]:
        result = []
        self.in_order_traversal(self.root, result)
        return result
    
    def get_stats(self) -> Dict:
        def count_nodes(node: AVLNode) -> int:
            if not node:
                return 0
            return 1 + count_nodes(node.left) + count_nodes(node.right)
        
        def get_tree_height(node: AVLNode) -> int:
            if not node:
                return 0
            return 1 + max(get_tree_height(node.left), get_tree_height(node.right))
        
        return {
            "nodes": count_nodes(self.root),
            "height": get_tree_height(self.root),
            "rotations": self.rotation_stats.copy()
        }
    
    def print_tree(self, node: AVLNode, level: int = 0, prefix: str = "Root: ") -> List[str]:
        if not node:
            return []
        
        result = []
        node_str = f"{node.prefix}/{node.mask.split('/')[-1] if '/' in node.mask else '24'}"
        result.append(" " * (level * 4) + prefix + node_str)
        
        if node.left or node.right:
            if node.left:
                result.extend(self.print_tree(node.left, level + 1, "L--- "))
            else:
                result.append(" " * ((level + 1) * 4) + "L--- None")
            
            if node.right:
                result.extend(self.print_tree(node.right, level + 1, "R--- "))
            else:
                result.append(" " * ((level + 1) * 4) + "R--- None")
        
        return result

# ==================== MÓDULO 2: B-TREE PARA ÍNDICE PERSISTENTE ====================
class BTreeNode:
    def __init__(self, order: int, leaf: bool = False):
        self.order = order
        self.keys = []
        self.values = []
        self.children = []
        self.leaf = leaf

class BTree:
    def __init__(self, order: int, error_log: ErrorLogQueue):
        self.root = BTreeNode(order, True)
        self.order = order
        self.error_log = error_log
        self.split_count = 0
        self.merge_count = 0
    
    def search(self, key: str, node: BTreeNode = None) -> Optional[Any]:
        if node is None:
            node = self.root
        
        i = 0
        while i < len(node.keys) and key > node.keys[i]:
            i += 1
        
        if i < len(node.keys) and key == node.keys[i]:
            return node.values[i]
        
        if node.leaf:
            return None
        
        return self.search(key, node.children[i])
    
    def insert(self, key: str, value: Any):
        root = self.root
        
        if len(root.keys) == (2 * self.order) - 1:
            new_root = BTreeNode(self.order, False)
            new_root.children.append(self.root)
            self.split(new_root, 0)
            self.root = new_root
            self.split_count += 1
        
        self.insert_non_full(self.root, key, value)
    
    def insert_non_full(self, node: BTreeNode, key: str, value: Any):
        i = len(node.keys) - 1
        
        if node.leaf:
            node.keys.append(None)
            node.values.append(None)
            
            while i >= 0 and key < node.keys[i]:
                node.keys[i + 1] = node.keys[i]
                node.values[i + 1] = node.values[i]
                i -= 1
            
            node.keys[i + 1] = key
            node.values[i + 1] = value
        else:
            while i >= 0 and key < node.keys[i]:
                i -= 1
            
            i += 1
            
            if len(node.children[i].keys) == (2 * self.order) - 1:
                self.split(node, i)
                self.split_count += 1
                if key > node.keys[i]:
                    i += 1
            
            self.insert_non_full(node.children[i], key, value)
    
    def split(self, parent: BTreeNode, index: int):
        order = self.order
        child = parent.children[index]
        
        new_child = BTreeNode(order, child.leaf)
        parent.keys.insert(index, child.keys[order - 1])
        parent.values.insert(index, child.values[order - 1])
        parent.children.insert(index + 1, new_child)
        
        new_child.keys = child.keys[order:(2 * order - 1)]
        new_child.values = child.values[order:(2 * order - 1)]
        child.keys = child.keys[0:(order - 1)]
        child.values = child.values[0:(order - 1)]
        
        if not child.leaf:
            new_child.children = child.children[order:(2 * order)]
            child.children = child.children[0:order]
    
    def in_order_traversal(self, node: BTreeNode, result: List[Tuple[str, str]]) -> None:
        if node:
            for i in range(len(node.keys)):
                if not node.leaf:
                    self.in_order_traversal(node.children[i], result)
                result.append((node.keys[i], node.values[i]))
            
            if not node.leaf:
                self.in_order_traversal(node.children[len(node.keys)], result)
    
    def get_all(self) -> List[Tuple[str, str]]:
        result = []
        self.in_order_traversal(self.root, result)
        return result
    
    def get_stats(self) -> Dict:
        def count_nodes(node: BTreeNode) -> int:
            if not node:
                return 0
            count = 1
            for child in node.children:
                count += count_nodes(child)
            return count
        
        def get_tree_height(node: BTreeNode) -> int:
            if not node:
                return 0
            height = 1
            if node.children:
                height += get_tree_height(node.children[0])
            return height
        
        return {
            "order": self.order,
            "height": get_tree_height(self.root),
            "nodes": count_nodes(self.root),
            "splits": self.split_count,
            "merges": self.merge_count
        }

# ==================== MÓDULO 3: TRIE PARA PREFIJOS IP Y POLÍTICAS ====================
class TrieNode:
    def __init__(self):
        self.children = {}
        self.is_prefix = False
        self.policies = {}

class IPTrie:
    def __init__(self, error_log: ErrorLogQueue):
        self.root = TrieNode()
        self.error_log = error_log
    
    def ip_to_octets(self, ip: str) -> List[int]:
        return [int(octet) for octet in ip.split('.')]
    
    def insert(self, prefix: str, mask: str) -> TrieNode:
        try:
            ip_octets = self.ip_to_octets(prefix)
            mask_bits = int(mask.split('/')[-1]) if '/' in mask else 24
            node = self.root
            
            for i in range((mask_bits + 7) // 8):  # Número de octetos completos
                octet = ip_octets[i] if i < len(ip_octets) else 0
                if octet not in node.children:
                    node.children[octet] = TrieNode()
                node = node.children[octet]
            
            node.is_prefix = True
            return node
        except Exception as e:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            self.error_log.enqueue(timestamp, "TrieInsertError", str(e), f"policy set {prefix} {mask}")
            return None
    
    def find_exact(self, prefix: str, mask: str) -> Optional[TrieNode]:
        try:
            ip_octets = self.ip_to_octets(prefix)
            mask_bits = int(mask.split('/')[-1]) if '/' in mask else 24
            node = self.root
            
            for i in range((mask_bits + 7) // 8):
                octet = ip_octets[i] if i < len(ip_octets) else 0
                if octet not in node.children:
                    return None
                node = node.children[octet]
            
            return node if node.is_prefix else None
        except Exception as e:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            self.error_log.enqueue(timestamp, "TrieSearchError", str(e), f"find {prefix} {mask}")
            return None
    
    def longest_prefix_match(self, ip: str) -> Optional[TrieNode]:
        try:
            ip_octets = self.ip_to_octets(ip)
            node = self.root
            best_match = None
            
            for i in range(4):  # IPv4 tiene 4 octetos
                octet = ip_octets[i] if i < len(ip_octets) else 0
                if octet not in node.children:
                    break
                node = node.children[octet]
                if node.is_prefix:
                    best_match = node
            
            return best_match
        except Exception as e:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            self.error_log.enqueue(timestamp, "TrieMatchError", str(e), f"match {ip}")
            return None
    
    def set_policy(self, prefix: str, mask: str, policy_type: str, value: Any) -> bool:
        node = self.find_exact(prefix, mask)
        if node:
            node.policies[policy_type] = value
            return True
        return False
    
    def unset_policy(self, prefix: str, mask: str, policy_type: str) -> bool:
        node = self.find_exact(prefix, mask)
        if node and policy_type in node.policies:
            del node.policies[policy_type]
            return True
        return False
    
    def get_policy(self, ip: str) -> Dict:
        node = self.longest_prefix_match(ip)
        return node.policies if node else {}
    
    def print_tree(self, node: TrieNode = None, level: int = 0, prefix: str = "") -> List[str]:
        if node is None:
            node = self.root
            prefix = "Root"
        
        result = []
        policy_str = ", ".join([f"{k}={v}" for k, v in node.policies.items()]) if node.policies else "{}"
        
        if node == self.root:
            result.append(f"{prefix} {policy_str}")
        else:
            result.append("  " * (level - 1) + f"L___ {prefix} {policy_str}")
        
        for octet, child in sorted(node.children.items()):
            child_prefix = f"{prefix}.{octet}" if prefix else f"{octet}"
            if prefix == "Root":
                child_prefix = f"{octet}"
            result.extend(self.print_tree(child, level + 1, child_prefix))
        
        return result

# ==================== CLASE PRINCIPAL DEL ROUTER ====================
class Router:
    def __init__(self, name: str = "Router"):
        self.name = name
        self.error_log = ErrorLogQueue()
        self.routing_table = AVLTree(self.error_log)
        self.config_index = BTree(4, self.error_log)  # B-tree de orden 4
        self.policy_trie = IPTrie(self.error_log)
        self.arp_table = {}  # Tabla ARP simplificada (IP -> MAC)
        self.running_config = {}
        self.snapshot_counter = 0
        
        # Cargar datos por defecto
        self.load_default_data()
    
    def load_default_data(self):
        # Rutas por defecto
        self.routing_table.add_route("10.0.0.0", "255.255.255.0", "192.168.1.2", 10)
        self.routing_table.add_route("172.16.0.0", "255.255.0.0", "192.168.1.3", 5)
        self.routing_table.add_route("192.168.0.0", "255.255.255.0", "192.168.1.4", 15)
        
        # Políticas por defecto
        self.policy_trie.insert("10.0.0.0", "255.255.0.0")
        self.policy_trie.set_policy("10.0.0.0", "255.255.0.0", "ttl-min", 3)
        
        self.policy_trie.insert("10.0.2.0", "255.255.255.0")
        self.policy_trie.set_policy("10.0.2.0", "255.255.255.0", "block", True)
        
        # Entradas ARP por defecto
        self.arp_table["192.168.1.2"] = "aa:bb:cc:dd:ee:ff"
        self.arp_table["192.168.1.3"] = "aa:bb:cc:dd:ee:fe"
        self.arp_table["192.168.1.4"] = "aa:bb:cc:dd:ee:fd"
    
    def save_config(self, filename: str = "router_config.json"):
        config = {
            "name": self.name,
            "routes": self.routing_table.get_routes(),
            "policies": self.get_all_policies(),
            "arp_table": self.arp_table,
            "running_config": self.running_config
        }
        
        try:
            with open(filename, 'w') as f:
                json.dump(config, f, indent=2)
            return True
        except Exception as e:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            self.error_log.enqueue(timestamp, "ConfigSaveError", str(e), f"save config {filename}")
            return False
    
    def load_config(self, filename: str = "router_config.json"):
        try:
            with open(filename, 'r') as f:
                config = json.load(f)
            
            self.name = config.get("name", self.name)
            
            # Cargar rutas
            for route in config.get("routes", []):
                self.routing_table.add_route(
                    route["prefix"], 
                    route["mask"], 
                    route["next_hop"], 
                    route["metric"]
                )
            
            # Cargar políticas
            for policy in config.get("policies", []):
                self.policy_trie.insert(policy["prefix"], policy["mask"])
                for policy_type, value in policy.get("policies", {}).items():
                    self.policy_trie.set_policy(policy["prefix"], policy["mask"], policy_type, value)
            
            # Cargar ARP table
            self.arp_table = config.get("arp_table", self.arp_table)
            self.running_config = config.get("running_config", self.running_config)
            
            return True
        except Exception as e:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            self.error_log.enqueue(timestamp, "ConfigLoadError", str(e), f"load config {filename}")
            return False
    
    def get_all_policies(self) -> List[Dict]:
        # Esta función necesitaría ser implementada para recorrer el trie y obtener todas las políticas
        # Por simplicidad, aquí retornamos una lista vacía
        return []
    
    def save_snapshot(self, key: str):
        filename = f"snap_{self.snapshot_counter:05d}.cfg"
        self.snapshot_counter += 1
        
        if self.save_config(filename):
            self.config_index.insert(key, filename)
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            print(f"[OK] snapshot {key} -> file: {filename} (indexed)")
        else:
            print(f"[ERROR] Failed to save snapshot {key}")
    
    def load_snapshot(self, key: str):
        filename = self.config_index.search(key)
        if filename and os.path.exists(filename):
            if self.load_config(filename):
                print(f"[OK] Loaded snapshot {key} from {filename}")
            else:
                print(f"[ERROR] Failed to load snapshot {key}")
        else:
            print(f"[ERROR] Snapshot {key} not found")
    
    def show_snapshots(self):
        snapshots = self.config_index.get_all()
        for key, filename in snapshots:
            print(f"{key} -> {filename}")
    
    def btree_stats(self):
        stats = self.config_index.get_stats()
        print(f"order={stats['order']} height={stats['height']} nodes={stats['nodes']} splits={stats['splits']} merges={stats['merges']}")
    
    def ip_route_add(self, prefix: str, mask: str, next_hop: str, metric: int = 1):
        self.routing_table.add_route(prefix, mask, next_hop, metric)
        print(f"Added route: {prefix}/{mask.split('/')[-1] if '/' in mask else '24'} via {next_hop} metric {metric}")
    
    def ip_route_del(self, prefix: str, mask: str):
        self.routing_table.delete_route(prefix, mask)
        print(f"Deleted route: {prefix}/{mask.split('/')[-1] if '/' in mask else '24'}")
    
    def show_ip_route(self):
        routes = self.routing_table.get_routes()
        if not routes:
            print("No routes in table")
            return
        
        for route in routes:
            print(f"{route['prefix']}/{route['mask'].split('/')[-1] if '/' in route['mask'] else '24'} via {route['next_hop']} metric {route['metric']}")
        
        print("Default: none")
    
    def show_route_avl_stats(self):
        stats = self.routing_table.get_stats()
        print(f"nodes={stats['nodes']} height={stats['height']} rotations: LL={stats['rotations']['LL']} LR={stats['rotations']['LR']} RL={stats['rotations']['RL']} RR={stats['rotations']['RR']}")
    
    def show_ip_route_tree(self):
        tree_lines = self.routing_table.print_tree(self.routing_table.root)
        for line in tree_lines:
            print(line)
    
    def policy_set(self, prefix: str, mask: str, policy_type: str, value: Any):
        # Crear el nodo si no existe
        node = self.policy_trie.find_exact(prefix, mask)
        if not node:
            node = self.policy_trie.insert(prefix, mask)
        
        if node:
            if policy_type == "block":
                self.policy_trie.set_policy(prefix, mask, "block", True)
                print(f"Set policy: {prefix}/{mask.split('/')[-1] if '/' in mask else '24'} -> block")
            elif policy_type == "ttl-min":
                self.policy_trie.set_policy(prefix, mask, "ttl-min", value)
                print(f"Set policy: {prefix}/{mask.split('/')[-1] if '/' in mask else '24'} -> ttl-min={value}")
            else:
                print(f"Unknown policy type: {policy_type}")
        else:
            print(f"Failed to set policy for {prefix}/{mask}")
    
    def policy_unset(self, prefix: str, mask: str, policy_type: str):
        if self.policy_trie.unset_policy(prefix, mask, policy_type):
            print(f"Unset policy: {prefix}/{mask.split('/')[-1] if '/' in mask else '24'} -> {policy_type}")
        else:
            print(f"Policy not found: {prefix}/{mask} -> {policy_type}")
    
    def show_ip_prefix_tree(self):
        tree_lines = self.policy_trie.print_tree()
        for line in tree_lines:
            print(line)
    
    def show_error_log(self, n: int = None):
        logs = self.error_log.get_logs(n)
        if not logs:
            print("No errors in log")
            return
        
        for log in logs:
            print(f"{log['timestamp']} [{log['error_type']}] {log['message']} (command: {log['command']})")
    
    def forward_packet(self, dest_ip: str, ttl: int = 64):
        print(f"Forwarding packet to {dest_ip} with TTL {ttl}")
        
        # 1. Consultar políticas en el trie
        policies = self.policy_trie.get_policy(dest_ip)
        if policies:
            print(f"Policies found: {policies}")
            
            # Verificar si está bloqueado
            if policies.get("block", False):
                print("Packet blocked by policy")
                return
            
            # Verificar TTL mínimo
            min_ttl = policies.get("ttl-min", 1)
            if ttl < min_ttl:
                print(f"Packet discarded: TTL {ttl} < minimum {min_ttl}")
                return
        
        # 2. Consultar tabla de rutas AVL
        route = self.routing_table.lookup(dest_ip)
        if route:
            print(f"Next hop: {route.next_hop} via route {route.prefix}/{route.mask}")
            
            # 3. Validar con tabla ARP
            if route.next_hop in self.arp_table:
                print(f"MAC address: {self.arp_table[route.next_hop]}")
                print("Packet forwarded successfully")
            else:
                print("ARP resolution failed - packet discarded")
        else:
            print("No route found - packet discarded")

# ==================== INTERFAZ DE LÍNEA DE COMANDOS ====================
class RouterCLI:
    def __init__(self):
        self.router = Router("Router1")
        self.prompt = f"{self.router.name}# "
        self.running = True
        
        # Cargar configuración si existe
        if os.path.exists("router_config.json"):
            self.router.load_config("router_config.json")
    
    def parse_command(self, command: str):
        parts = command.strip().split()
        if not parts:
            return
        
        cmd = parts[0].lower()
        args = parts[1:]
        
        try:
            if cmd == "ip":
                if len(args) >= 4 and args[0] == "route" and args[1] == "add":
                    # ip route add <prefix> <mask> via <next_hop> [metric N]
                    prefix = args[2]
                    mask = args[3]
                    next_hop = None
                    metric = 1
                    
                    if "via" in args:
                        via_index = args.index("via")
                        if via_index + 1 < len(args):
                            next_hop = args[via_index + 1]
                    
                    if "metric" in args:
                        metric_index = args.index("metric")
                        if metric_index + 1 < len(args):
                            metric = int(args[metric_index + 1])
                    
                    if prefix and mask and next_hop:
                        self.router.ip_route_add(prefix, mask, next_hop, metric)
                    else:
                        print("Invalid command syntax: ip route add <prefix> <mask> via <next_hop> [metric N]")
                
                elif len(args) >= 3 and args[0] == "route" and args[1] == "del":
                    # ip route del <prefix> <mask>
                    prefix = args[2]
                    mask = args[3] if len(args) > 3 else "255.255.255.0"
                    self.router.ip_route_del(prefix, mask)
                
                else:
                    print("Unknown ip command")
            
            elif cmd == "show":
                if len(args) >= 1 and args[0] == "ip" and args[1] == "route":
                    self.router.show_ip_route()
                
                elif len(args) >= 2 and args[0] == "route" and args[1] == "avl-stats":
                    self.router.show_route_avl_stats()
                
                elif len(args) >= 1 and args[0] == "ip" and args[1] == "route-tree":
                    self.router.show_ip_route_tree()
                
                elif len(args) >= 1 and args[0] == "snapshots":
                    self.router.show_snapshots()
                
                elif len(args) >= 1 and args[0] == "ip" and args[1] == "prefix-tree":
                    self.router.show_ip_prefix_tree()
                
                elif len(args) >= 1 and args[0] == "error-log":
                    n = int(args[1]) if len(args) > 1 else None
                    self.router.show_error_log(n)
                
                else:
                    print("Unknown show command")
            
            elif cmd == "policy":
                if len(args) >= 4 and args[0] == "set":
                    # policy set <prefix> <mask> <type> [value]
                    prefix = args[1]
                    mask = args[2]
                    policy_type = args[3]
                    value = True
                    
                    if policy_type == "ttl-min" and len(args) > 4:
                        value = int(args[4])
                    
                    self.router.policy_set(prefix, mask, policy_type, value)
                
                elif len(args) >= 4 and args[0] == "unset":
                    # policy unset <prefix> <mask> <type>
                    prefix = args[1]
                    mask = args[2]
                    policy_type = args[3]
                    self.router.policy_unset(prefix, mask, policy_type)
                
                else:
                    print("Unknown policy command")
            
            elif cmd == "save":
                if len(args) >= 1:
                    self.router.save_snapshot(args[0])
                else:
                    self.router.save_config()
                    print("Configuration saved")
            
            elif cmd == "load":
                if len(args) >= 1:
                    self.router.load_snapshot(args[0])
                else:
                    self.router.load_config()
                    print("Configuration loaded")
            
            elif cmd == "btree-stats":
                self.router.btree_stats()
            
            elif cmd == "forward":
                if len(args) >= 1:
                    dest_ip = args[0]
                    ttl = int(args[1]) if len(args) > 1 else 64
                    self.router.forward_packet(dest_ip, ttl)
                else:
                    print("Usage: forward <dest_ip> [ttl]")
            
            elif cmd == "clear":
                os.system('cls' if os.name == 'nt' else 'clear')
            
            elif cmd == "exit":
                self.running = False
            
            else:
                print("Unknown command. Available commands:")
                print("  ip route add <prefix> <mask> via <next_hop> [metric N]")
                print("  ip route del <prefix> <mask>")
                print("  show ip route")
                print("  show route avl-stats")
                print("  show ip route-tree")
                print("  show ip prefix-tree")
                print("  show snapshots")
                print("  show error-log [n]")
                print("  policy set <prefix> <mask> <type> [value]")
                print("  policy unset <prefix> <mask> <type>")
                print("  save [snapshot_name]")
                print("  load [snapshot_name]")
                print("  btree-stats")
                print("  forward <dest_ip> [ttl]")
                print("  clear")
                print("  exit")
        
        except Exception as e:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            self.router.error_log.enqueue(timestamp, "CLIError", str(e), command)
            print(f"Error executing command: {e}")
    
    def run(self):
        print("Router CLI Simulator")
        print("Type 'exit' to quit, 'help' for available commands")
        
        while self.running:
            try:
                command = input(self.prompt)
                self.parse_command(command)
            except KeyboardInterrupt:
                print("\nUse 'exit' to quit")
            except EOFError:
                break

# ==================== EJECUCIÓN PRINCIPAL ====================
if __name__ == "__main__":
    cli = RouterCLI()
    cli.run()