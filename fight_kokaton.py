import os
import random
import sys
import time
import pygame as pg
import math


WIDTH = 1100  # ゲームウィンドウの幅
HEIGHT = 650  # ゲームウィンドウの高さ
NUM_OF_BOMBS = 5  
os.chdir(os.path.dirname(os.path.abspath(__file__)))


def check_bound(obj_rct: pg.Rect) -> tuple[bool, bool]:
    """
    オブジェクトが画面内or画面外を判定し，真理値タプルを返す関数
    引数：こうかとんや爆弾，ビームなどのRect
    戻り値：横方向，縦方向のはみ出し判定結果（画面内：True／画面外：False）
    """
    yoko, tate = True, True
    if obj_rct.left < 0 or WIDTH < obj_rct.right: 
        yoko = False
    if obj_rct.top < 0 or HEIGHT < obj_rct.bottom:
        tate = False
    return yoko, tate


class Bird:
    """
    ゲームキャラクター（こうかとん）に関するクラス
    """
    delta = {  
        pg.K_UP: (0, -5),
        pg.K_DOWN: (0, +5),
        pg.K_LEFT: (-5, 0),
        pg.K_RIGHT: (+5, 0),
    }
    img0 = pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9)
    img = pg.transform.flip(img0, True, False) 
    imgs = {  
        (+5, 0): img,  # 右
        (+5, -5): pg.transform.rotozoom(img, 45, 0.9),  # 右上
        (0, -5): pg.transform.rotozoom(img, 90, 0.9),  # 上
        (-5, -5): pg.transform.rotozoom(img0, -45, 0.9),  # 左上
        (-5, 0): img0,  # 左
        (-5, +5): pg.transform.rotozoom(img0, 45, 0.9),  # 左下
        (0, +5): pg.transform.rotozoom(img, -90, 0.9),  # 下
        (+5, +5): pg.transform.rotozoom(img, -45, 0.9),  # 右下
    }

    def __init__(self, xy: tuple[int, int]):
        """
        こうかとん画像Surfaceを生成する
        引数 xy：こうかとん画像の初期位置座標タプル
        """
        self.img = __class__.imgs[(+5, 0)]
        self.rct: pg.Rect = self.img.get_rect()
        self.rct.center = xy
        self.dire = (+5, 0)  

    def change_img(self, num: int, screen: pg.Surface):
        """
        こうかとん画像を切り替え，画面に転送する
        引数1 num：こうかとん画像ファイル名の番号
        引数2 screen：画面Surface
        """
        self.img = pg.transform.rotozoom(pg.image.load(f"fig/{num}.png"), 0, 0.9)
        screen.blit(self.img, self.rct)

    def update(self, key_lst: list[bool], screen: pg.Surface):
        """
        押下キーに応じてこうかとんを移動させる
        引数1 key_lst：押下キーの真理値リスト
        引数2 screen：画面Surface
        """
        sum_mv = [0, 0]
        for k, mv in __class__.delta.items():
            if key_lst[k]:
                sum_mv[0] += mv[0]
                sum_mv[1] += mv[1]
        self.rct.move_ip(sum_mv)
        if check_bound(self.rct) != (True, True):
            self.rct.move_ip(-sum_mv[0], -sum_mv[1])
        if not (sum_mv[0] == 0 and sum_mv[1] == 0):
            self.img = __class__.imgs[tuple(sum_mv)]
            self.dire = tuple(sum_mv)  
        screen.blit(self.img, self.rct)


class Beam:
    """
    こうかとんが放つビームに関するクラス
    """
    def __init__(self, bird: Bird):
        """
        ビーム画像Surfaceを生成する
        引数 bird：ビームを放つこうかとん（Birdインスタンス）
        """
        vx, vy = bird.dire
        
        angle = math.degrees(math.atan2(-vy, vx))
        
        self.img = pg.transform.rotozoom(pg.image.load("fig/beam.png"), angle, 1.0)
        
        self.rct = self.img.get_rect()
        
        self.rct.centerx = bird.rct.centerx + bird.rct.width * vx / 5
        self.rct.centery = bird.rct.centery + bird.rct.height * vy / 5
        
        self.vx, self.vy = vx, vy

    def update(self, screen: pg.Surface):
        """
        ビームを速度ベクトルself.vx, self.vyに基づき移動させる
        引数 screen：画面Surface
        """
        self.rct.move_ip(self.vx, self.vy)
        screen.blit(self.img, self.rct)
        if self.rct.left > WIDTH or self.rct.right < 0 or self.rct.top > HEIGHT or self.rct.bottom < 0:
            return False
        return True


class Bomb:
    """
    爆弾に関するクラス
    """
    def __init__(self, color: tuple[int, int, int], rad: int):
        """
        引数に基づき爆弾円Surfaceを生成する
        引数1 color：爆弾円の色タプル
        引数2 rad：爆弾円の半径
        """
        self.img = pg.Surface((2*rad, 2*rad))
        pg.draw.circle(self.img, color, (rad, rad), rad)
        self.img.set_colorkey((0, 0, 0))
        self.rct = self.img.get_rect()
        self.rct.center = random.randint(0, WIDTH), random.randint(0, HEIGHT)
        self.vx, self.vy = +5, +5

    def update(self, screen: pg.Surface):
        """
        爆弾を速度ベクトルself.vx, self.vyに基づき移動させる
        引数 screen：画面Surface
        """
        yoko, tate = check_bound(self.rct)
        if not yoko:
            self.vx *= -1
        if not tate:
            self.vy *= -1
        self.rct.move_ip(self.vx, self.vy)
        screen.blit(self.img, self.rct)


class Score:
    """
    スコア表示に関するクラス
    """
    def __init__(self):
        """
        スコア表示の初期化
        """
        self.fonto = pg.font.SysFont("hgp創英角ﾎﾟｯﾌﾟ体", 30) 
        self.color = (0, 0, 255)  
        self.score = 0  
        self.img = self.fonto.render(f"Score: {self.score}", True, self.color)
        self.rect = self.img.get_rect()
        self.rect.x = 100
        self.rect.y = HEIGHT - 50

    def update(self, screen: pg.Surface):
        """
        現在のスコアを表示させる文字列Surfaceの生成
        スクリーンにblit
        """
        self.img = self.fonto.render(f"Score: {self.score}", True, self.color)
        screen.blit(self.img, self.rect)
    
    def add_score(self, points: int = 1):
        """
        スコアを加算する
        """
        self.score += points


class Explosion:
    """
    爆発エフェクトに関するクラス
    """
    def __init__(self, center: tuple[int, int]):
        """
        爆発エフェクトの初期化
        引数 center：爆発の中心座標
        """
        original_img = pg.image.load("fig/explosion.gif")
        flip_img = pg.transform.flip(original_img, True, True) 
        
        self.imgs = [original_img, flip_img]
        self.rct = original_img.get_rect()
        self.rct.center = center 
        self.life = 50 
        self.frame = 0 

    def update(self, screen: pg.Surface):
        """
        爆発エフェクトを更新する
        引数 screen：画面Surface
        """
        self.life -= 1
        
        if self.life > 0:
            self.frame += 1
            current_img = self.imgs[self.frame % 2] 
            screen.blit(current_img, self.rct)
            return True  
        return False


def main():
    pg.display.set_caption("たたかえ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))    
    bg_img = pg.image.load("fig/pg_bg.jpg")
    bird = Bird((300, 200))
    
    bombs = [Bomb((255, 0, 0), 10) for _ in range(NUM_OF_BOMBS)]
    
    beams = [] 
    
    explosions = []
    
    score = Score() 
    clock = pg.time.Clock()
    tmr = 0
    
    while True:
        for event in pg.event.get():
            if event.type == pg.QUIT:
                return
            if event.type == pg.KEYDOWN and event.key == pg.K_SPACE:
                beams.append(Beam(bird))
        
        screen.blit(bg_img, [0, 0])
        
        for bomb in bombs:
            if bird.rct.colliderect(bomb.rct):
                bird.change_img(8, screen)
                
                fonto = pg.font.Font(None, 80)
                txt = fonto.render("Game Over", True, (255, 0, 0))
                screen.blit(txt, [WIDTH//2-150, HEIGHT//2])
                
                pg.display.update()
                time.sleep(1)
                return
        # issue提案↓
        # ビームと爆弾の衝突判定処理
        for beam in beams:
             # 爆弾リストを後ろから前に向かって走査（要素削除時のインデックスずれを防ぐため）
            for i in range(len(bombs)-1, -1, -1):
                 # ビームと爆弾の矩形衝突判定 
                if beam.rct.colliderect(bombs[i].rct):
                     # スコアを1点加算
                    score.add_score(1)
                    # 爆発エフェクトを爆弾の中心位置に追加
                    explosions.append(Explosion(bombs[i].rct.center))
                    # 衝突したビームをNoneに設定
                    beams[beams.index(beam)] = None
                    # 衝突した爆弾をリストから削除
                    bombs.pop(i)
                    bird.change_img(6, screen) 
                    break
        
        beams = [beam for beam in beams if beam is not None]
        
        for beam in beams:
            if not beam.update(screen): 
                beams[beams.index(beam)] = None
        
        beams = [beam for beam in beams if beam is not None]
        
        explosions = [explosion for explosion in explosions if explosion.life > 0]
        
        for explosion in explosions:
            explosion.update(screen)
        
        key_lst = pg.key.get_pressed()
        bird.update(key_lst, screen)
        
        for bomb in bombs:
            bomb.update(screen)
        
        score.update(screen)
        
        if len(bombs) == 0:
            font = pg.font.SysFont("hgp創英角ﾎﾟｯﾌﾟ体", 80)
            text = font.render("You Win!", True, (0, 255, 0))
            text_rect = text.get_rect(center=(WIDTH//2, HEIGHT//2))
            screen.blit(text, text_rect)
            pg.display.update()
            time.sleep(2)
            return
        
        pg.display.update()
        tmr += 1
        clock.tick(50)


if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()