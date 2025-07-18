import bpy
import gpu
import gpu_extras.batch
import copy
import mathutils

# ブレンダーに登録するアドオン情報
bl_info = {
    "name": "レベルエディタ",
    "author": "Naoya Miyamoto",
    "version": (1, 0),
    "blender": (3, 3, 1),
    "location": "",
    "description": "レベルエディタ",
    "warning": "",
    "wiki_url": "",
    "tracker_url": "",
    "category": "Object"
}

#アドオン有効化時のコールバック
def register():
    # Blenderにクラスを登録
    for cls in classes:
        bpy.utils.register_class(cls)
    
    # メニューバーに項目を追加
    bpy.types.TOPBAR_MT_editor_menus.append(TOPBAR_MT_my_menu.submenu)
    
    # 3Dビューに描画関数を追加削除
    DrawCollider.handle = bpy.types.SpaceView3D.draw_handler_add(DrawCollider.draw_collider,(),"WINDOW", "POST_VIEW")
    
    print("レベルエディタが有効化されました。")

from .stretch_vertex import MYADDON_OT_stretch_vertex

from .create_ico_sphere import MYADDON_OT_create_ico_sphere

from .export_scene import MYADDON_OT_export_scene

from .my_menu import TOPBAR_MT_my_menu

from .add_filename import MYADDON_OT_add_filename

from .file_name import OBJECT_PT_file_name

from .collider import OBJECT_PT_collider

from .add_collider import MYADDON_OT_add_collider

#アドオン無効化時のコールバック
def unregister():
    # メニューバーから項目を削除
    bpy.types.TOPBAR_MT_editor_menus.remove(TOPBAR_MT_my_menu.submenu)
    
    # 3Dビューから描画関数を削除
    bpy.types.SpaceView3D.draw_handler_remove(DrawCollider.handle,"WINDOW")
    
    # Blenderからクラスを削除
    for cls in classes:
        bpy.utils.unregister_class(cls)
    print("レベルエディタが無効化されました。")
    
    # メニュー項目描画
def draw_menu_manual(self, context):
    # self : 呼び出し元のクラスインスタンス。C++でいうthisポインタ
    # context : カーソルを合わせた時のポップアップのカスタマイズなどに使用

    # トップバーの「エディターメニュー」に項目（オペレータ）を追加
    self.layout.operator("wm.url_open_preset", text="Manual", icon='HELP')


# コライダー描画
class DrawCollider:
    
    # 描画ハンドル
    handle = None
    
    # 3Dビューに登録する描画関数
    def draw_collider():
            
        # 頂点データ
        vertices = {"pos":[]}
        # インデックスデータ
        indices = []
        
        # 各頂点の、オブジェクト中心からのオフセット
        offsets = [
                    [-0.5,-0.5,-0.5],
                    [+0.5,-0.5,-0.5],
                    [-0.5,+0.5,-0.5],
                    [+0.5,+0.5,-0.5],
                    [-0.5,-0.5,+0.5],
                    [+0.5,-0.5,+0.5],
                    [-0.5,+0.5,+0.5],
                    [+0.5,+0.5,+0.5],
        ]
    
        # 立方体X,Y,Z方向サイズ
        size = [2,2,2]
        
        # 現在シーンのオブジェクトを走査
        for object in bpy.context.scene.objects:
            
            # 
            if not "collider" in object:
                continue
            
            # 
            center = mathutils.Vector((0,0,0))
            size = mathutils.Vector((2,2,2))
            
            # 
            center[0]=object["collider_center"][0]
            center[1]=object["collider_center"][1]
            center[2]=object["collider_center"][2]
            size[0]=object["collider_size"][0]
            size[1]=object["collider_size"][1]
            size[2]=object["collider_size"][2]
            
            # 追加前の頂点数
            start = len(vertices["pos"])
            
            # Boxの8頂点分回す
            for offset in offsets:
                
                # オブジェクトの中心座標をコピー
                pos = copy.copy(center)
                
                # 中心点を基準に各頂点ごとずらす
                pos[0]+=offset[0]*size[0]
                pos[1]+=offset[1]*size[1]
                pos[2]+=offset[2]*size[2]
                
                # ローカル座標からワールド座標に変換
                pos = object.matrix_world @ pos
                
                # 頂点データリストに座標を追加
                vertices['pos'].append(pos)
                
                # 
                indices.append([start+0,start+1])
                indices.append([start+2,start+3])
                indices.append([start+0,start+2])
                indices.append([start+1,start+3])
                
                # 
                indices.append([start+4,start+5])
                indices.append([start+6,start+7])
                indices.append([start+4,start+6])
                indices.append([start+5,start+7])
                
                # 
                indices.append([start+0,start+4])
                indices.append([start+1,start+5])
                indices.append([start+2,start+6])
                indices.append([start+3,start+7])
                
        
            # ビルトインのシェーダを取得
            shader = gpu.shader.from_builtin("UNIFORM_COLOR")
        
            # バッチを生成(引数 : シェーダ、トポロジー、頂点データ、インデックスデータ)
            batch = gpu_extras.batch.batch_for_shader(shader, "LINES", vertices,indices = indices)
        
            # シェーダのパラメータ設定
            color = [0.5, 1.0, 1.0, 1.0]
            shader.bind()
            shader.uniform_float("color",color)
            # 描画
            batch.draw(shader)

# Blenderに登録するクラスリスト   
classes = (
    MYADDON_OT_stretch_vertex,
    MYADDON_OT_create_ico_sphere,
    MYADDON_OT_export_scene,
    MYADDON_OT_add_filename,
    OBJECT_PT_file_name,
    MYADDON_OT_add_collider,
    OBJECT_PT_collider,
    TOPBAR_MT_my_menu,
)